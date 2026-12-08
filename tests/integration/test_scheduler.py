from datetime import timedelta

import pytest
from sqlalchemy import select

from backend.core.config import get_settings
from database.base import utcnow
from database.enums import JobStatus
from database.models import AppSettings, JobRun
from scheduler import registry
from scheduler.jobs import MAX_ATTEMPTS, enqueue_once, reclaim_expired, run_job
from scheduler.registry import JobSpec
from scheduler.tick import run_tick


@pytest.fixture
def temp_registry(monkeypatch):
    monkeypatch.setattr(registry, "_REGISTRY", {})
    return registry


def ok_handler(db, job):
    return {"echo": job.payload}


def boom_handler(db, job):
    raise RuntimeError("provider exploded")


def test_enqueue_once_is_idempotent(db):
    first = enqueue_once(db, "t", "daily_plan:2026-12-09", {"a": 1})
    second = enqueue_once(db, "t", "daily_plan:2026-12-09", {"a": 2})
    db.commit()
    assert first is not None and second is None
    assert db.scalar(select(JobRun.payload)) == {"a": 1}


def test_run_job_success_records_result(db):
    job_id = enqueue_once(db, "t", "k1", {"x": 1})
    db.commit()
    assert run_job(db, job_id, ok_handler, external=False) is JobStatus.SUCCEEDED
    job = db.get(JobRun, job_id)
    db.refresh(job)
    assert job.status is JobStatus.SUCCEEDED and job.attempts == 1 and job.result == {"echo": {"x": 1}}


def test_failures_retry_then_fail_permanently(db):
    job_id = enqueue_once(db, "t", "k2")
    db.commit()
    for attempt in range(1, MAX_ATTEMPTS + 1):
        with pytest.raises(RuntimeError):
            run_job(db, job_id, boom_handler, external=False)
        job = db.get(JobRun, job_id)
        db.refresh(job)
        assert job.attempts == attempt
        assert "provider exploded" in job.error
    assert job.status is JobStatus.FAILED and job.finished_at is not None


def test_second_claim_is_skipped(db):
    job_id = enqueue_once(db, "t", "k3")
    db.commit()
    run_job(db, job_id, ok_handler, external=False)
    assert run_job(db, job_id, ok_handler, external=False) is JobStatus.SKIPPED


def test_external_job_cancelled_when_kill_switch_engaged(auth_client, db):
    auth_client.post("/api/controls/kill-switch", json={"engaged": True})
    job_id = enqueue_once(db, "t", "k4")
    db.commit()
    assert run_job(db, job_id, ok_handler, external=True) is JobStatus.CANCELLED
    # Internal bookkeeping jobs still run.
    internal = enqueue_once(db, "t", "k5")
    db.commit()
    assert run_job(db, internal, ok_handler, external=False) is JobStatus.SUCCEEDED


def test_expired_leases_are_reclaimed(db):
    now = utcnow()
    a = JobRun(job_type="t", idempotency_key="lost-1", status=JobStatus.RUNNING, attempts=1,
               celery_task_id="abc", lease_expires_at=now - timedelta(minutes=1))
    b = JobRun(job_type="t", idempotency_key="lost-2", status=JobStatus.RUNNING, attempts=MAX_ATTEMPTS,
               lease_expires_at=now - timedelta(minutes=1))
    c = JobRun(job_type="t", idempotency_key="alive", status=JobStatus.RUNNING, attempts=1,
               lease_expires_at=now + timedelta(minutes=10))
    db.add_all([a, b, c])
    db.commit()
    assert reclaim_expired(db, now) == [a.id]
    db.commit()
    assert (a.status, a.celery_task_id) == (JobStatus.QUEUED, None)
    assert b.status is JobStatus.FAILED
    assert c.status is JobStatus.RUNNING


def test_tick_dispatches_registered_jobs_once(db, temp_registry):
    temp_registry.register(JobSpec("research.collect", ok_handler, external=True))
    temp_registry.register(JobSpec("video.render", ok_handler, external=True, queue="video"))
    enqueue_once(db, "research.collect", "r:1")
    enqueue_once(db, "video.render", "v:1")
    enqueue_once(db, "mystery.type", "m:1")
    db.commit()

    sent = []
    summary = run_tick(db, get_settings(), utcnow(), lambda q, jid: sent.append((q, jid)) or f"task-{len(sent)}")
    db.commit()
    assert sorted(summary["dispatched"]) == ["r:1", "v:1"]
    assert sorted(q for q, _ in sent) == ["default", "video"]
    assert summary["failed_unknown_type"] == ["m:1"]
    assert db.get(AppSettings, 1).scheduler_heartbeat_at is not None
    assert len(summary["todays_slots"]) == 5

    # A second tick does not dispatch the same jobs again.
    again = run_tick(db, get_settings(), utcnow(), lambda q, jid: "x")
    assert again["dispatched"] == []


def test_tick_holds_external_jobs_while_kill_switch_engaged(auth_client, db, temp_registry):
    temp_registry.register(JobSpec("publish.reel", ok_handler, external=True))
    temp_registry.register(JobSpec("housekeeping", ok_handler, external=False))
    auth_client.post("/api/controls/kill-switch", json={"engaged": True})
    enqueue_once(db, "publish.reel", "p:1")
    enqueue_once(db, "housekeeping", "h:1")
    db.commit()
    summary = run_tick(db, get_settings(), utcnow(), lambda q, jid: "t")
    assert summary["kill_switch"] is True
    assert summary["dispatched"] == ["h:1"]
    assert summary["held_by_kill_switch"] == 1


def test_tick_follows_dashboard_settings(auth_client, db):
    auth_client.put("/api/settings", json={"daily_reel_target": 2, "timezone": "Europe/London"})
    summary = run_tick(db, get_settings(), utcnow(), lambda q, jid: "t")
    assert len(summary["todays_slots"]) == 2
    assert all(s.endswith("+00:00") for s in summary["todays_slots"])  # London in December = UTC
