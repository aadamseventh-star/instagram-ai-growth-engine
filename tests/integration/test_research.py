import json
from datetime import datetime, time, timedelta
from decimal import Decimal
from pathlib import Path

import pytest
from sqlalchemy import func, select

from backend.core import config as config_module
from backend.core.config import get_settings
from database.base import utcnow
from database.defaults import ensure_defaults
from database.enums import IntegrationStatus, JobStatus, LedgerStatus, ObservationKind, SeedKind
from database.models import (
    AppSettings,
    Budget,
    CostLedgerEntry,
    Integration,
    JobRun,
    ResearchObservation,
    ResearchSeed,
    ResearchSource,
)
from integrations.hasdata_mcp import HasDataAuthError, HasDataError, ToolResult
from research_engine.runner import run_research
from research_engine.source import REQUIRED_TOOLS, TOOL_ACCOUNT_REELS, TOOL_POPULAR_REELS, TOOL_TRENDING
from scheduler.jobs import enqueue_once, run_job
from scheduler.tick import run_tick

FIXTURES = Path(__file__).parents[1] / "fixtures" / "hasdata"
TZ = "Asia/Kolkata"
NOW = datetime.fromisoformat("2026-12-08T03:00:00+00:00")  # 08:30 in Kolkata


def fixture(name):
    return json.loads((FIXTURES / name).read_text())


class FakeSource:
    """Stands in for HasData. Responses are the synthetic fixtures; no network, no credits."""

    provider = "hasdata"

    def __init__(self, responses=None, tools=REQUIRED_TOOLS):
        self.calls = []
        self.tools = set(tools)
        self.responses = responses or {
            TOOL_TRENDING: fixture("synthetic_trending.json"),
            TOOL_ACCOUNT_REELS: fixture("synthetic_account_reels.json"),
            TOOL_POPULAR_REELS: fixture("synthetic_popular_reels.json"),
        }

    def list_tools(self):
        return self.tools

    def call(self, tool, arguments):
        self.calls.append((tool, arguments))
        response = self.responses[tool]
        if isinstance(response, Exception):
            raise response
        if callable(response):
            response = response(arguments)
        return ToolResult(tool, arguments, response, json.dumps(response))


@pytest.fixture
def setup(db):
    ensure_defaults(db, get_settings(), NOW.date())
    db.add_all([
        ResearchSeed(pillar="science", kind=SeedKind.ACCOUNT, value="example_science", priority=5),
        ResearchSeed(pillar="engineering_history", kind=SeedKind.KEYWORD, value="traffic jams"),
        ResearchSeed(pillar="ai_tech", kind=SeedKind.KEYWORD, value="disabled one", enabled=False),
    ])
    db.commit()
    return db


def set_limit(db, credits):
    db.execute(Budget.__table__.update().values(research_credit_limit=credits))
    db.commit()


def ledger(db, status=None):
    q = select(func.coalesce(func.sum(CostLedgerEntry.units), 0))
    if status:
        q = q.where(CostLedgerEntry.status == status)
    return Decimal(db.scalar(q))


def test_refuses_to_call_without_a_credit_limit(setup):
    source = FakeSource()
    report = run_research(setup, source, get_settings(), NOW, tz=TZ)
    assert source.calls == []
    assert "no monthly research credit limit" in report.stopped_reason
    assert setup.scalar(select(func.count(CostLedgerEntry.id))) == 0


def test_full_run_records_sources_credits_and_observations(setup):
    set_limit(setup, 1000)
    source = FakeSource()
    report = run_research(setup, source, get_settings(), NOW, tz=TZ)

    assert [c[0] for c in source.calls] == [TOOL_TRENDING, TOOL_ACCOUNT_REELS, TOOL_POPULAR_REELS]
    assert source.calls[1][1] == {"handle": "example_science", "limit": 12}  # priority 5 first
    assert report.live_calls == 3 and report.stopped_reason is None
    assert ledger(setup, LedgerStatus.COMMITTED) == 30 and ledger(setup, LedgerStatus.RESERVED) == 0
    assert setup.scalar(select(func.count(ResearchSource.id))) == 3

    reels = setup.scalars(select(ResearchObservation).where(ResearchObservation.kind == ObservationKind.REEL)
                          .order_by(ResearchObservation.external_id)).all()
    assert [r.external_id for r in reels] == ["SYNTH001", "SYNTH002", "SYNTH101", "SYNTH102"]
    by_id = {r.external_id: r for r in reels}
    assert by_id["SYNTH001"].views == 120000 and by_id["SYNTH001"].pillar == "science"
    assert by_id["SYNTH002"].views is None  # missing metric stays NULL
    assert by_id["SYNTH101"].category == "traffic jams" and by_id["SYNTH101"].position == 1
    trending = setup.scalars(select(ResearchObservation.topic).where(
        ResearchObservation.kind == ObservationKind.TRENDING_KEYWORD)).all()
    assert sorted(trending) == ["science experiments", "solar eclipse"]
    assert report.observations_created == 6

    seed = setup.scalar(select(ResearchSeed).where(ResearchSeed.value == "example_science"))
    assert seed.last_collected_at == NOW and seed.last_error is None
    assert setup.scalar(select(Integration.status)) == IntegrationStatus.CONNECTED
    assert "views" in report.fields_found[TOOL_ACCOUNT_REELS]


def test_second_run_uses_cache_and_spends_nothing(setup):
    set_limit(setup, 1000)
    run_research(setup, FakeSource(), get_settings(), NOW, tz=TZ)
    source = FakeSource()
    report = run_research(setup, source, get_settings(), NOW + timedelta(hours=1), tz=TZ)
    assert source.calls == [] and report.cache_hits == 3
    assert report.observations_created == 0  # same day: deduplicated
    assert ledger(setup) == 30


def test_stops_at_the_credit_limit(setup):
    set_limit(setup, 15)
    source = FakeSource()
    report = run_research(setup, source, get_settings(), NOW, tz=TZ)
    assert len(source.calls) == 1
    assert "limit reached" in report.stopped_reason
    assert ledger(setup) == 10


def test_rejected_key_releases_credits_and_stops(setup):
    set_limit(setup, 1000)
    source = FakeSource({TOOL_TRENDING: HasDataAuthError("HasData API error: 401 Unauthorized", 401)})
    report = run_research(setup, source, get_settings(), NOW, tz=TZ)
    assert len(source.calls) == 1 and "401" in report.stopped_reason and report.fatal
    assert ledger(setup, LedgerStatus.RELEASED) == 10 and ledger(setup, LedgerStatus.COMMITTED) == 0
    integration = setup.scalar(select(Integration))
    assert integration.status == IntegrationStatus.ERROR and "401" in integration.last_error


def test_one_failing_seed_does_not_stop_the_others(setup):
    set_limit(setup, 1000)
    responses = {
        TOOL_TRENDING: fixture("synthetic_trending.json"),
        TOOL_ACCOUNT_REELS: HasDataError("HasData API error: 400 Bad Request", 400),
        TOOL_POPULAR_REELS: fixture("synthetic_popular_reels.json"),
    }
    report = run_research(setup, FakeSource(responses), get_settings(), NOW, tz=TZ)
    assert report.live_calls == 3 and len(report.errors) == 1
    seed = setup.scalar(select(ResearchSeed).where(ResearchSeed.value == "example_science"))
    assert "400" in seed.last_error and seed.last_collected_at is None
    assert ledger(setup, LedgerStatus.COMMITTED) == 20 and ledger(setup, LedgerStatus.RELEASED) == 10


def test_error_field_is_recorded_without_observations(setup):
    set_limit(setup, 1000)
    responses = {
        TOOL_TRENDING: fixture("synthetic_trending.json"),
        TOOL_ACCOUNT_REELS: fixture("synthetic_error_field.json"),
        TOOL_POPULAR_REELS: fixture("synthetic_popular_reels.json"),
    }
    run_research(setup, FakeSource(responses), get_settings(), NOW, tz=TZ)
    seed = setup.scalar(select(ResearchSeed).where(ResearchSeed.value == "example_science"))
    assert seed.last_error == "Account is private or does not exist"
    assert setup.scalar(select(func.count()).where(ResearchObservation.owner_handle == "example_science")) == 0
    # The request succeeded at HasData, so its credits are counted, and the error response is not cached.
    assert ledger(setup, LedgerStatus.COMMITTED) == 30
    source = FakeSource(responses)
    run_research(setup, source, get_settings(), NOW + timedelta(minutes=5), tz=TZ)
    assert [c[0] for c in source.calls] == [TOOL_ACCOUNT_REELS]


def test_kill_switch_and_missing_tools_prevent_calls(setup):
    set_limit(setup, 1000)
    source = FakeSource(tools={TOOL_TRENDING})
    report = run_research(setup, source, get_settings(), NOW, tz=TZ)
    assert source.calls == [] and "no longer offers" in report.stopped_reason

    setup.execute(AppSettings.__table__.update().values(kill_switch_engaged=True))
    setup.commit()
    source = FakeSource()
    assert run_research(setup, source, get_settings(), NOW, tz=TZ).stopped_reason == "kill switch engaged"
    assert source.calls == []


def test_per_run_call_cap(setup, monkeypatch):
    set_limit(setup, 1000)
    monkeypatch.setenv("RESEARCH_MAX_CALLS_PER_RUN", "2")
    config_module.get_settings.cache_clear()
    try:
        source = FakeSource()
        report = run_research(setup, source, get_settings(), NOW, tz=TZ)
    finally:
        config_module.get_settings.cache_clear()
    assert len(source.calls) == 2 and "per-run call limit" in report.stopped_reason


# --- scheduling ------------------------------------------------------------------------------------


def test_tick_enqueues_one_research_run_per_day_only_while_automation_runs(setup):
    settings = get_settings()
    after = datetime.combine(NOW.date(), time(1, 0), tzinfo=NOW.tzinfo)  # 06:30 Kolkata, after 06:00
    before = datetime.combine(NOW.date(), time(0, 0), tzinfo=NOW.tzinfo)  # 05:30 Kolkata

    assert run_tick(setup, settings, after, lambda q, j: "t")["research_enqueued"] is False  # automation off
    setup.execute(AppSettings.__table__.update().values(automation_running=True))
    setup.commit()
    assert run_tick(setup, settings, before, lambda q, j: "t")["research_enqueued"] is False
    assert run_tick(setup, settings, after, lambda q, j: "t")["research_enqueued"] is True
    assert run_tick(setup, settings, after + timedelta(minutes=1), lambda q, j: "t")["research_enqueued"] is False
    keys = setup.scalars(select(JobRun.idempotency_key).where(JobRun.job_type == "research.run")).all()
    assert keys == ["research.run:2026-12-08"]


def test_non_retryable_errors_fail_without_retry(db):
    job_id = enqueue_once(db, "t", "k-auth")
    db.commit()

    def handler(db_, job):
        raise HasDataAuthError("HasData API error: 401 Unauthorized", 401)

    with pytest.raises(HasDataAuthError):
        run_job(db, job_id, handler, external=False, now=utcnow())
    job = db.get(JobRun, job_id)
    db.refresh(job)
    assert job.status == JobStatus.FAILED and job.attempts == 1


# --- API -------------------------------------------------------------------------------------------


def test_seed_api_validates_normalises_and_audits(auth_client):
    r = auth_client.post("/api/research/seeds", json={"pillar": "science", "kind": "account", "value": "@NatGeo"})
    assert r.status_code == 201, r.text
    seed = r.json()
    assert seed["value"] == "natgeo"
    assert auth_client.post("/api/research/seeds",
                            json={"pillar": "science", "kind": "account", "value": "natgeo"}).status_code == 409
    assert auth_client.post("/api/research/seeds",
                            json={"pillar": "nope", "kind": "keyword", "value": "x"}).status_code == 422
    assert auth_client.post("/api/research/seeds",
                            json={"pillar": "science", "kind": "account", "value": "bad handle!"}).status_code == 422
    r = auth_client.post("/api/research/seeds",
                         json={"pillar": "psychology", "kind": "keyword", "value": "#Habit   Formation"})
    assert r.json()["value"] == "habit formation"

    r = auth_client.patch(f"/api/research/seeds/{seed['id']}", json={"enabled": False, "priority": 3})
    assert r.json()["enabled"] is False and r.json()["priority"] == 3
    assert auth_client.delete(f"/api/research/seeds/{seed['id']}").status_code == 204
    assert [s["value"] for s in auth_client.get("/api/research/seeds").json()["items"]] == ["habit formation"]
    actions = [a["action"] for a in auth_client.get("/api/logs/audit").json()["items"]]
    assert {"research.seed.create", "research.seed.update", "research.seed.delete"} <= set(actions)


def test_run_now_requires_key_and_limit(auth_client, monkeypatch, db):
    r = auth_client.post("/api/research/run", json={})
    assert r.status_code == 409 and "HASDATA_API_KEY" in r.json()["detail"]

    monkeypatch.setenv("HASDATA_API_KEY", "test-placeholder")
    config_module.get_settings.cache_clear()
    try:
        r = auth_client.post("/api/research/run", json={})
        assert r.status_code == 409 and "credit limit" in r.json()["detail"]
        assert auth_client.put("/api/budgets/current", json={"research_credit_limit": 500}).status_code == 200
        r = auth_client.post("/api/research/run", json={"include_trending": False})
        assert r.status_code == 202, r.text
        status = auth_client.get("/api/research/status").json()
    finally:
        config_module.get_settings.cache_clear()
    assert status["configured"] is True
    assert status["credits"] == {"used_month": 0.0, "limit_month": 500, "per_call_estimate": 10,
                                 "note": status["credits"]["note"]}
    assert status["runs"][0]["status"] == "queued" and status["runs"][0]["trigger"] == "manual"
    job = db.scalar(select(JobRun).where(JobRun.job_type == "research.run"))
    assert job.payload == {"trigger": "manual", "include_trending": False}


def test_observations_endpoint_returns_new_fields(auth_client, setup):
    set_limit(setup, 1000)
    run_research(setup, FakeSource(), get_settings(), NOW, tz=TZ)
    items = auth_client.get("/api/research/observations?kind=reel").json()["items"]
    assert items[0]["views"] == 120000 and items[0]["owner_handle"] == "example_science"
    assert {i["kind"] for i in items} == {"reel"}
    assert any(i["views"] is None for i in items)


def test_job_fails_without_retry_when_the_key_is_rejected(setup, monkeypatch):
    from research_engine import jobs

    set_limit(setup, 1000)
    source = FakeSource({TOOL_TRENDING: HasDataAuthError("HasData API error: 401 Unauthorized", 401)})
    monkeypatch.setattr(jobs, "build_source", lambda: source)
    job_id = enqueue_once(setup, jobs.JOB_TYPE, "research.run:test")
    setup.commit()
    with pytest.raises(jobs.ResearchRunError):
        run_job(setup, job_id, jobs.handle, external=True)
    job = setup.get(JobRun, job_id)
    setup.refresh(job)
    assert job.status == JobStatus.FAILED and job.attempts == 1 and "401" in job.error
    assert ledger(setup, LedgerStatus.RELEASED) == 10


def test_job_succeeds_and_returns_the_report(setup, monkeypatch):
    from research_engine import jobs

    set_limit(setup, 1000)
    monkeypatch.setattr(jobs, "build_source", lambda: FakeSource())
    job_id = enqueue_once(setup, jobs.JOB_TYPE, "research.run:test-ok", {"trigger": "manual"})
    setup.commit()
    assert run_job(setup, job_id, jobs.handle, external=True) == JobStatus.SUCCEEDED
    job = setup.get(JobRun, job_id)
    setup.refresh(job)
    assert job.result["live_calls"] == 3 and job.result["observations_created"] == 6
