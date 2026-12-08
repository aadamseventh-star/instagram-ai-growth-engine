"""Scheduler job: ``research.run`` (external: it calls HasData and spends credits)."""

from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy.orm import Session

from backend.core.config import get_settings
from database.base import utcnow
from database.enums import IntegrationStatus
from database.models import AppSettings, JobRun
from integrations.hasdata_mcp import PROVIDER, HasDataAuthError, HasDataMCPClient
from research_engine.runner import run_research, set_integration
from research_engine.source import InstagramResearchSource
from scheduler.registry import JobSpec, register

JOB_TYPE = "research.run"


class ResearchRunError(RuntimeError):
    """The run could not use the provider at all. Retrying will not help until the owner fixes it."""

    retryable = False


def build_source() -> InstagramResearchSource:
    settings = get_settings()
    if settings.hasdata_api_key is None:
        raise HasDataAuthError("HASDATA_API_KEY is not configured")
    return HasDataMCPClient(settings.hasdata_mcp_url, settings.hasdata_api_key.get_secret_value(),
                            timeout=settings.hasdata_timeout_seconds)


def handle(db: Session, job: JobRun) -> dict[str, Any]:
    settings = get_settings()
    app = db.get(AppSettings, 1)
    tz = app.timezone if app is not None else settings.default_timezone
    payload = job.payload or {}
    seed_ids = [uuid.UUID(s) for s in payload["seed_ids"]] if payload.get("seed_ids") else None
    try:
        source = build_source()
    except HasDataAuthError as exc:
        set_integration(db, PROVIDER, IntegrationStatus.NOT_CONFIGURED, utcnow(), str(exc))
        db.commit()
        raise
    report = run_research(db, source, settings, utcnow(), tz=tz,
                          include_trending=payload.get("include_trending", True), seed_ids=seed_ids)
    if report.fatal:
        raise ResearchRunError(report.stopped_reason or "research provider unusable")
    return report.as_dict()


register(JobSpec(JOB_TYPE, handle, external=True))
