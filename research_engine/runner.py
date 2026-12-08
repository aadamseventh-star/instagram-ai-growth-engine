"""One research run: trending keywords, then the owner's seeds in priority order.

For each request: reuse a fresh cached response if there is one; otherwise reserve credits, call the tool,
store the raw response, commit or release the credits, and write observations. Each request is committed
on its own, so money already spent is always recorded even if a later request fails.

The run stops early, without spending more, when the kill switch is engaged, the credit limit is reached,
the API key is rejected or the HasData account is out of credits.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from backend.core.config import Settings
from backend.core.logging import get_logger
from database.enums import IntegrationStatus, ObservationKind, SeedKind
from database.models import Integration, ResearchObservation, ResearchSeed
from integrations.hasdata_mcp import (
    HasDataAuthError,
    HasDataCreditsError,
    HasDataError,
    ToolResult,
)
from research_engine import cache, credits
from research_engine.normalize import normalize_reels, normalize_trending
from research_engine.source import (
    ACCOUNT_REELS_LIMIT,
    REQUIRED_TOOLS,
    TOOL_ACCOUNT_REELS,
    TOOL_POPULAR_REELS,
    TOOL_TRENDING,
    InstagramResearchSource,
)
from scheduler.jobs import kill_switch_engaged

log = get_logger(__name__)


@dataclass
class Request:
    tool: str
    arguments: dict[str, Any]
    ttl: timedelta
    seed: ResearchSeed | None = None

    @property
    def label(self) -> str:
        return f"{self.seed.kind.value}:{self.seed.value}" if self.seed else "trending"


@dataclass
class RunReport:
    live_calls: int = 0
    cache_hits: int = 0
    credits_committed: int = 0
    observations_created: int = 0
    stopped_reason: str | None = None
    fatal: bool = False  # the provider itself is unusable (bad key, no credits, tools gone): fail the job
    errors: list[str] = field(default_factory=list)
    fields_found: dict[str, list[str]] = field(default_factory=dict)  # tool -> normalised fields present

    def as_dict(self) -> dict[str, Any]:
        return {
            "live_calls": self.live_calls, "cache_hits": self.cache_hits,
            "credits_committed_estimate": self.credits_committed,
            "observations_created": self.observations_created, "stopped_reason": self.stopped_reason,
            "fatal": self.fatal,
            "errors": self.errors[:50], "fields_found": self.fields_found,
        }


def plan_requests(db: Session, settings: Settings, *, include_trending: bool,
                  seed_ids: list[uuid.UUID] | None = None) -> list[Request]:
    requests: list[Request] = []
    if include_trending:
        requests.append(Request(TOOL_TRENDING, {}, timedelta(hours=settings.research_cache_hours_trending)))
    q = select(ResearchSeed).where(ResearchSeed.enabled.is_(True))
    if seed_ids is not None:
        q = q.where(ResearchSeed.id.in_(seed_ids))
    seeds = db.scalars(q.order_by(ResearchSeed.priority.desc(),
                                  ResearchSeed.last_collected_at.asc().nulls_first())).all()
    for seed in seeds:
        if seed.kind == SeedKind.ACCOUNT:
            requests.append(Request(TOOL_ACCOUNT_REELS, {"handle": seed.value, "limit": ACCOUNT_REELS_LIMIT},
                                    timedelta(hours=settings.research_cache_hours_account), seed))
        else:
            requests.append(Request(TOOL_POPULAR_REELS, {"keyword": seed.value},
                                    timedelta(hours=settings.research_cache_hours_keyword), seed))
    return requests


def set_integration(db: Session, provider: str, status: IntegrationStatus, now: datetime,
                    error: str | None = None) -> None:
    row = db.scalar(select(Integration).where(Integration.provider == provider))
    if row is None:
        row = Integration(provider=provider)
        db.add(row)
    row.status = status
    row.last_checked_at = now
    row.last_error = error


def _write_observations(db: Session, req: Request, data: Any, source_id: uuid.UUID, research_date: Any,
                        report: RunReport) -> int:
    rows: list[dict[str, Any]] = []
    if req.tool == TOOL_TRENDING:
        for kw in normalize_trending(data):
            rows.append({
                "kind": ObservationKind.TRENDING_KEYWORD, "source_url": kw.source_url, "topic": kw.keyword,
                "category": kw.section, "position": kw.position, "confidence": 1.0,
            })
        report.fields_found[req.tool] = ["keyword", "section", "position"] if rows else []
    else:
        reels = normalize_reels(data)
        found: set[str] = set()
        for reel in reels:
            found.update(reel.found_keys)
            rows.append({
                "kind": ObservationKind.REEL, "source_url": reel.source_url, "external_id": reel.external_id,
                "owner_handle": reel.owner_handle, "topic": (reel.caption or "(no caption)")[:500],
                "hook": reel.hook, "views": reel.views, "likes": reel.likes, "comments": reel.comments,
                "posted_at": reel.posted_at, "hashtags": reel.hashtags, "position": reel.position,
                "category": req.seed.value if req.seed and req.seed.kind == SeedKind.KEYWORD else None,
                "pillar": req.seed.pillar if req.seed else None, "confidence": reel.completeness,
            })
        report.fields_found[req.tool] = sorted(found | set(report.fields_found.get(req.tool, [])))
    if not rows:
        return 0
    for r in rows:
        r.update(id=uuid.uuid4(), source_id=source_id, seed_id=req.seed.id if req.seed else None,
                 research_date=research_date)
    result = db.execute(
        insert(ResearchObservation).values(rows)
        .on_conflict_do_nothing(constraint="uq_research_observations_daily")
        .returning(ResearchObservation.id)
    )
    return len(result.all())


def run_research(
    db: Session, source: InstagramResearchSource, settings: Settings, now: datetime, *, tz: str,
    include_trending: bool = True, seed_ids: list[uuid.UUID] | None = None,
) -> RunReport:
    report = RunReport()
    research_date = now.astimezone(ZoneInfo(tz)).date()
    if kill_switch_engaged(db):
        report.stopped_reason = "kill switch engaged"
        return report

    try:
        available = source.list_tools()
    except HasDataError as exc:
        report.stopped_reason = f"tool discovery failed: {exc}"
        report.fatal = True
        set_integration(db, source.provider, IntegrationStatus.ERROR, now, str(exc))
        db.commit()
        return report
    missing = REQUIRED_TOOLS - available
    if missing:
        report.stopped_reason = f"provider no longer offers required tools: {sorted(missing)}"
        report.fatal = True
        set_integration(db, source.provider, IntegrationStatus.ERROR, now, report.stopped_reason)
        db.commit()
        return report

    for req in plan_requests(db, settings, include_trending=include_trending, seed_ids=seed_ids):
        fp = cache.fingerprint(source.provider, req.tool, req.arguments)
        cached = cache.get_fresh(db, fp, now)
        if cached is not None:
            report.cache_hits += 1
            report.observations_created += _write_observations(db, req, cached.response_json, cached.id,
                                                               research_date, report)
            db.commit()
            continue

        if report.live_calls >= settings.research_max_calls_per_run:
            report.stopped_reason = f"per-run call limit reached ({settings.research_max_calls_per_run})"
            break
        try:
            entry = credits.reserve(db, provider=source.provider, credits=settings.hasdata_credits_per_call,
                                    now=now, tz=tz, kill_switch=kill_switch_engaged(db),
                                    ref=f"{req.tool}:{req.label}")
        except credits.CreditLimitError as exc:
            db.rollback()
            report.stopped_reason = str(exc)
            break
        db.commit()  # the reservation is visible to concurrent runs before the call

        report.live_calls += 1
        try:
            result: ToolResult = source.call(req.tool, req.arguments)
        except HasDataError as exc:
            credits.release(entry)
            cache.store(db, provider=source.provider, tool=req.tool, arguments=req.arguments, fp=fp, now=now,
                        ttl=timedelta(0), response=None, credits=None, error=str(exc)[:2000])
            report.errors.append(f"{req.label}: {exc}")
            if req.seed is not None:
                req.seed.last_error = str(exc)[:2000]
            if isinstance(exc, (HasDataAuthError, HasDataCreditsError)):
                set_integration(db, source.provider, IntegrationStatus.ERROR, now, str(exc)[:2000])
                report.stopped_reason = str(exc)
                report.fatal = True
                db.commit()
                break
            db.commit()
            continue

        credits.commit(entry, settings.hasdata_usd_per_credit)
        report.credits_committed += settings.hasdata_credits_per_call
        set_integration(db, source.provider, IntegrationStatus.CONNECTED, now)
        error_field = result.error_field
        stored = cache.store(
            db, provider=source.provider, tool=req.tool, arguments=req.arguments, fp=fp, now=now,
            ttl=req.ttl if error_field is None else timedelta(0),
            response=cache.as_json_object(result.data, result.text),
            credits=entry.units, error=error_field,
        )
        if req.seed is not None:
            req.seed.last_collected_at = now
            req.seed.last_error = error_field
        if error_field is not None:
            report.errors.append(f"{req.label}: {error_field}")
        else:
            report.observations_created += _write_observations(db, req, result.data, stored.id, research_date,
                                                               report)
        db.commit()

    log.info("research_run", **report.as_dict())
    return report
