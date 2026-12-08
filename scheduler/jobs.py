"""Durable job records (``job_runs``): Postgres is the source of truth, Celery only executes.

* :func:`enqueue_once` inserts a row keyed by a deterministic idempotency key. A second call with the same
  key is a no-op, so the scheduler can re-evaluate "what is due" every minute without double-enqueueing.
* :func:`run_job` wraps the execution: lease, attempt count, status and error are recorded, and work that
  touches external services refuses to start while the kill switch is engaged.
* :func:`reclaim_expired` re-queues jobs whose worker died mid-run (lease expired).
"""

from __future__ import annotations

import uuid
from collections.abc import Callable
from datetime import datetime, timedelta
from typing import Any

from sqlalchemy import select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from backend.services.control_flags import read_kill_switch
from database.base import utcnow, uuid7
from database.enums import JobStatus
from database.models import AppSettings, JobRun

DEFAULT_LEASE = timedelta(minutes=30)
MAX_ATTEMPTS = 3


class KillSwitchEngagedError(RuntimeError):
    pass


def enqueue_once(
    db: Session, job_type: str, idempotency_key: str, payload: dict[str, Any] | None = None
) -> uuid.UUID | None:
    """Insert a queued job. Returns its id, or None if a job with this key already exists."""
    stmt = (
        insert(JobRun)
        .values(id=uuid7(), job_type=job_type, idempotency_key=idempotency_key, payload=payload,
                status=JobStatus.QUEUED, attempts=0)
        .on_conflict_do_nothing(index_elements=[JobRun.idempotency_key])
        .returning(JobRun.id)
    )
    return db.execute(stmt).scalar_one_or_none()


def kill_switch_engaged(db: Session) -> bool:
    """Redis fast path; Postgres decides when Redis is unavailable. Engaged in *either* place wins."""
    db_value = bool(db.scalar(select(AppSettings.kill_switch_engaged).where(AppSettings.id == 1)))
    return db_value or bool(read_kill_switch())


def claim(db: Session, job_id: uuid.UUID, now: datetime, lease: timedelta = DEFAULT_LEASE) -> JobRun | None:
    """Atomically move a queued job to running. Returns None if another worker claimed it first."""
    row = db.execute(
        update(JobRun)
        .where(JobRun.id == job_id, JobRun.status == JobStatus.QUEUED)
        .values(status=JobStatus.RUNNING, attempts=JobRun.attempts + 1, started_at=now,
                lease_expires_at=now + lease, error=None)
        .returning(JobRun)
    ).scalar_one_or_none()
    return row


def run_job(
    db: Session,
    job_id: uuid.UUID,
    handler: Callable[[Session, JobRun], dict[str, Any] | None],
    *,
    external: bool,
    now: datetime | None = None,
) -> JobStatus:
    """Execute ``handler`` for a queued job and record the outcome.

    ``external=True`` marks work that calls third-party services or spends money; it is cancelled while
    the kill switch is engaged. The caller's transaction is committed at each state change so a crash
    leaves an accurate record.
    """
    now = now or utcnow()
    if external and kill_switch_engaged(db):
        db.execute(update(JobRun).where(JobRun.id == job_id, JobRun.status == JobStatus.QUEUED)
                   .values(status=JobStatus.CANCELLED, error="kill switch engaged", finished_at=now))
        db.commit()
        return JobStatus.CANCELLED

    job = claim(db, job_id, now)
    if job is None:
        db.rollback()
        return JobStatus.SKIPPED
    db.commit()

    try:
        result = handler(db, job)
    except Exception as exc:  # noqa: BLE001 - every failure is recorded, then re-raised for Celery retry
        db.rollback()
        # Errors marked ``retryable = False`` (bad API key, budget refused) fail at once: retrying cannot help.
        retry = job.attempts < MAX_ATTEMPTS and getattr(exc, "retryable", True)
        db.execute(update(JobRun).where(JobRun.id == job_id).values(
            status=JobStatus.QUEUED if retry else JobStatus.FAILED,
            error=f"{type(exc).__name__}: {exc}"[:4000],
            finished_at=None if retry else utcnow(),
            lease_expires_at=None,
            celery_task_id=None,  # the next tick re-dispatches it (natural >= 1 minute backoff)
        ))
        db.commit()
        raise
    db.execute(update(JobRun).where(JobRun.id == job_id).values(
        status=JobStatus.SUCCEEDED, result=result, finished_at=utcnow(), lease_expires_at=None))
    db.commit()
    return JobStatus.SUCCEEDED


def reclaim_expired(db: Session, now: datetime) -> list[uuid.UUID]:
    """Jobs left 'running' past their lease (worker crash/restart) go back to the queue, or fail
    permanently after MAX_ATTEMPTS. Returns the ids that were re-queued."""
    expired = db.scalars(
        select(JobRun).where(JobRun.status == JobStatus.RUNNING, JobRun.lease_expires_at < now)
    ).all()
    requeued: list[uuid.UUID] = []
    for job in expired:
        if job.attempts >= MAX_ATTEMPTS:
            job.status = JobStatus.FAILED
            job.error = "lease expired after maximum attempts (worker lost)"
            job.finished_at = now
        else:
            job.status = JobStatus.QUEUED
            job.error = "lease expired; re-queued"
            job.celery_task_id = None
            requeued.append(job.id)
        job.lease_expires_at = None
    return requeued
