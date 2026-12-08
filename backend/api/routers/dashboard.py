"""Read endpoints backing the dashboard pages.

Rule: a figure is returned only when the underlying data exists. Missing data is ``null`` (with an
``available: false`` flag where useful), never zero, so the UI can show "no data yet" rather than a
misleading number.
"""

from __future__ import annotations

import uuid
from datetime import date, datetime, timedelta
from decimal import Decimal
from typing import Any
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Query
from sqlalchemy import Select, and_, func, select
from sqlalchemy.dialects.postgresql import distinct_on
from sqlalchemy.orm import Session

from backend.api.deps import Auth, DbSession
from backend.api.routers.controls import load_app
from backend.core.config import get_settings
from backend.domain.content_state import ContentStatus
from backend.services.controls import snapshot
from database.base import utcnow
from database.defaults import month_start
from database.enums import CostCategory, IntegrationStatus, JobStatus, LedgerStatus, ObservationKind
from database.models import (
    AccountSnapshot,
    AuditLog,
    Budget,
    ContentItem,
    CostLedgerEntry,
    DailyPlan,
    InsightSnapshot,
    Integration,
    JobRun,
    PublishedMedia,
    PublishingSlot,
    QcReport,
    ResearchObservation,
    TopicCandidate,
    TopicScore,
)

router = APIRouter(prefix="/api", tags=["dashboard"])

S = ContentStatus
PRODUCTION_STATES = (S.RESEARCHING, S.FACT_CHECKING, S.SCRIPTING, S.PRODUCING, S.ASSEMBLING, S.QUALITY_CHECK,
                     S.QC_FAILED, S.PRODUCTION_FAILED)
QUEUE_STATES = (S.QC_PASSED, S.HELD, S.SCHEDULED, S.PUBLISHING, S.PUBLISH_FAILED)
PRODUCED_STATES = (S.QC_PASSED, S.HELD, S.SCHEDULED, S.PUBLISHING, S.PUBLISHED, S.PUBLISH_FAILED)
PAID_GENERATION = (CostCategory.LLM, CostCategory.VIDEO, CostCategory.IMAGE, CostCategory.TTS, CostCategory.STOCK,
                   CostCategory.MUSIC, CostCategory.OTHER)


def _f(value: Decimal | None) -> float | None:
    return float(value) if value is not None else None


def _latest_metric(metric: str) -> Select[uuid.UUID, float | None]:
    """Latest available value of one metric for each published media item."""
    return (
        select(InsightSnapshot.published_media_id, InsightSnapshot.value)
        .where(InsightSnapshot.metric_name == metric, InsightSnapshot.available.is_(True))
        .ext(distinct_on(InsightSnapshot.published_media_id))
        .order_by(InsightSnapshot.published_media_id, InsightSnapshot.captured_at.desc())
    )


def _metric_total(db: Session, metric: str) -> dict[str, Any]:
    sub = _latest_metric(metric).subquery()
    total, n = db.execute(select(func.sum(sub.c.value), func.count(sub.c.value))).one()
    return {"value": total, "sample_size": n, "available": n > 0}


def _month_bounds(app_tz: str) -> tuple[datetime, date]:
    today = utcnow().astimezone(ZoneInfo(app_tz)).date()
    start = month_start(today)
    return datetime(start.year, start.month, 1, tzinfo=ZoneInfo(app_tz)), start


def _ledger_sum(db: Session, since: datetime, categories: tuple[CostCategory, ...]) -> Decimal:
    return db.scalar(
        select(func.coalesce(func.sum(CostLedgerEntry.amount_usd), 0)).where(
            CostLedgerEntry.created_at >= since,
            CostLedgerEntry.status == LedgerStatus.COMMITTED,
            CostLedgerEntry.category.in_(categories),
        )
    ) or Decimal(0)


def _pillar_performance(db: Session) -> list[dict[str, Any]]:
    views = _latest_metric("views").subquery()
    rows = db.execute(
        select(ContentItem.pillar, func.count(PublishedMedia.id), func.avg(views.c.value), func.count(views.c.value))
        .join(PublishedMedia, PublishedMedia.content_id == ContentItem.id)
        .outerjoin(views, views.c.published_media_id == PublishedMedia.id)
        .group_by(ContentItem.pillar)
        .order_by(ContentItem.pillar)
    ).all()
    return [
        {"pillar": p, "published": n, "avg_views": avg, "views_sample_size": nv, "views_available": nv > 0}
        for p, n, avg, nv in rows
    ]


@router.get("/overview")
def overview(_: Auth, db: DbSession) -> dict[str, Any]:
    app, settings = load_app(db), get_settings()
    month_start_dt, _m = _month_bounds(app.timezone)
    week_ago = utcnow() - timedelta(days=7)

    follower_rows = db.execute(
        select(AccountSnapshot.captured_at, AccountSnapshot.followers_count)
        .where(
            AccountSnapshot.followers_count.is_not(None),
            AccountSnapshot.captured_at >= utcnow() - timedelta(days=30),
        )
        .order_by(AccountSnapshot.captured_at)
    ).all()
    counts = [int(n) for _t, n in follower_rows if n is not None]
    follower_growth = (counts[-1] - counts[0]) if len(counts) >= 2 else None

    research_credits = db.scalar(
        select(func.sum(CostLedgerEntry.units)).where(
            CostLedgerEntry.category == CostCategory.RESEARCH,
            CostLedgerEntry.status == LedgerStatus.COMMITTED,
            CostLedgerEntry.created_at >= month_start_dt,
        )
    )
    return {
        "controls": snapshot(app, settings),
        "daily_reel_target": app.daily_reel_target,
        "timezone": app.timezone,
        "reels_produced": db.scalar(select(func.count()).where(ContentItem.status.in_(PRODUCED_STATES))),
        "reels_published": db.scalar(select(func.count(PublishedMedia.id))),
        "failed_jobs_7d": db.scalar(
            select(func.count()).where(JobRun.status == JobStatus.FAILED, JobRun.created_at >= week_ago)
        ),
        "total_views": _metric_total(db, "views"),
        "total_reach": _metric_total(db, "reach"),
        "follower_growth_30d": {"value": follower_growth, "available": follower_growth is not None},
        "pillar_performance": _pillar_performance(db),
        "ai_spend_month_usd": float(_ledger_sum(db, month_start_dt, PAID_GENERATION)),
        "research_credits_used_month": _f(research_credits) or 0.0,
    }


@router.get("/research/observations")
def research_observations(
    _: Auth, db: DbSession, pillar: str | None = None, kind: ObservationKind | None = None,
    limit: int = Query(100, le=500),
) -> dict[str, Any]:
    q = select(ResearchObservation).order_by(ResearchObservation.research_date.desc(),
                                             ResearchObservation.views.desc().nulls_last(),
                                             ResearchObservation.created_at.desc()).limit(limit)
    if pillar:
        q = q.where(ResearchObservation.pillar == pillar)
    if kind:
        q = q.where(ResearchObservation.kind == kind)
    items = db.scalars(q).all()
    return {"items": [
        {"id": str(o.id), "kind": o.kind.value, "source_url": o.source_url,
         "research_date": o.research_date.isoformat(), "topic": o.topic, "hook": o.hook,
         "owner_handle": o.owner_handle, "posted_at": o.posted_at.isoformat() if o.posted_at else None,
         "views": o.views, "likes": o.likes, "comments": o.comments, "hashtags": o.hashtags,
         "position": o.position, "category": o.category, "pillar": o.pillar,
         "observed_pattern": o.observed_pattern, "confidence": o.confidence}
        for o in items
    ]}


@router.get("/topics")
def topics(_: Auth, db: DbSession, plan_date: date | None = None) -> dict[str, Any]:
    q = select(DailyPlan).order_by(DailyPlan.plan_date.desc()).limit(1)
    if plan_date:
        q = select(DailyPlan).where(DailyPlan.plan_date == plan_date)
    plan = db.scalar(q)
    if plan is None:
        return {"plan": None, "candidates": []}
    rows = db.execute(
        select(TopicCandidate, TopicScore)
        .outerjoin(TopicScore, TopicScore.candidate_id == TopicCandidate.id)
        .where(TopicCandidate.plan_id == plan.id)
        .order_by(TopicCandidate.rank.nulls_last())
    ).all()
    dims = ("curiosity", "relevance", "novelty", "emotional_appeal", "share_potential", "visual_potential",
            "factual_confidence", "competition")
    return {
        "plan": {"plan_date": plan.plan_date.isoformat(), "target_count": plan.target_count, "timezone": plan.timezone},
        "candidates": [
            {"id": str(c.id), "title": c.title, "pillar": c.pillar, "sub_topic": c.sub_topic, "rank": c.rank,
             "selected": c.selected, "exclusion_reason": c.exclusion_reason, "rationale": c.rationale,
             "score": None if s is None else {"total": s.total, "weights_version": s.weights_version,
                                              **{d: getattr(s, d) for d in dims}, "explanation": s.explanation}}
            for c, s in rows
        ],
    }


def _content_row(c: ContentItem) -> dict[str, Any]:
    return {"id": str(c.id), "content_key": c.content_key, "pillar": c.pillar, "topic": c.topic,
            "status": c.status.value, "slot_at": c.slot_at.isoformat() if c.slot_at else None,
            "duration_s": c.duration_s, "last_error": c.last_error, "updated_at": c.updated_at.isoformat()}


@router.get("/calendar")
def calendar(_: Auth, db: DbSession, start: date, end: date) -> dict[str, Any]:
    app = load_app(db)
    tz = ZoneInfo(app.timezone)
    start_dt = datetime(start.year, start.month, start.day, tzinfo=tz)
    end_dt = datetime(end.year, end.month, end.day, tzinfo=tz) + timedelta(days=1)
    items = db.scalars(
        select(ContentItem).where(and_(ContentItem.slot_at >= start_dt, ContentItem.slot_at < end_dt))
        .order_by(ContentItem.slot_at)
    ).all()
    slots = db.scalars(select(PublishingSlot).order_by(PublishingSlot.position)).all()
    return {
        "timezone": app.timezone,
        "slots": [{"position": s.position, "local_time": s.local_time.isoformat(timespec="minutes"),
                   "weekday_mask": s.weekday_mask, "enabled": s.enabled} for s in slots],
        "items": [_content_row(c) for c in items],
    }


def _qc(report: QcReport | None) -> dict[str, Any] | None:
    return None if report is None else {"passed": report.passed, "checks": report.checks}


@router.get("/production")
def production(_: Auth, db: DbSession) -> dict[str, Any]:
    items = db.scalars(
        select(ContentItem).where(ContentItem.status.in_(PRODUCTION_STATES)).order_by(ContentItem.updated_at.desc())
    ).all()
    latest_qc = {
        r.content_id: r for r in db.scalars(
            select(QcReport).where(QcReport.content_id.in_([c.id for c in items]))
            .order_by(QcReport.content_id, QcReport.created_at.desc()).ext(distinct_on(QcReport.content_id))
        )
    } if items else {}
    return {"items": [
        {**_content_row(c), "qc": _qc(latest_qc.get(c.id))}
        for c in items
    ]}


@router.get("/publishing/queue")
def publishing_queue(_: Auth, db: DbSession) -> dict[str, Any]:
    items = db.scalars(
        select(ContentItem).where(ContentItem.status.in_(QUEUE_STATES)).order_by(ContentItem.slot_at.nulls_last())
    ).all()
    return {"items": [_content_row(c) for c in items]}


@router.get("/published")
def published(_: Auth, db: DbSession, limit: int = Query(100, le=500)) -> dict[str, Any]:
    rows = db.execute(
        select(PublishedMedia, ContentItem).join(ContentItem, ContentItem.id == PublishedMedia.content_id)
        .order_by(PublishedMedia.published_at.desc()).limit(limit)
    ).all()
    ids = [pm.id for pm, _c in rows]
    metrics: dict[uuid.UUID, dict[str, float | None]] = {i: {} for i in ids}
    if ids:
        latest = db.execute(
            select(InsightSnapshot.published_media_id, InsightSnapshot.metric_name, InsightSnapshot.value)
            .where(InsightSnapshot.published_media_id.in_(ids), InsightSnapshot.available.is_(True))
            .ext(distinct_on(InsightSnapshot.published_media_id, InsightSnapshot.metric_name))
            .order_by(
                InsightSnapshot.published_media_id, InsightSnapshot.metric_name, InsightSnapshot.captured_at.desc()
            )
        ).all()
        for media_id, name, value in latest:
            metrics[media_id][name] = value
    return {"items": [
        {"content": _content_row(c), "ig_media_id": pm.ig_media_id, "permalink": pm.permalink,
         "published_at": pm.published_at.isoformat(), "metrics": metrics[pm.id]}
        for pm, c in rows
    ]}


@router.get("/analytics/pillars")
def analytics_pillars(_: Auth, db: DbSession) -> dict[str, Any]:
    return {"items": _pillar_performance(db),
            "note": "Associations only; differences between pillars do not establish causes."}


@router.get("/costs")
def costs(_: Auth, db: DbSession) -> dict[str, Any]:
    app = load_app(db)
    month_start_dt, month = _month_bounds(app.timezone)
    budget = db.scalar(select(Budget).where(Budget.period_month == month))
    by_provider = db.execute(
        select(CostLedgerEntry.provider, CostLedgerEntry.category, CostLedgerEntry.status,
               func.sum(CostLedgerEntry.amount_usd), func.sum(CostLedgerEntry.units))
        .where(CostLedgerEntry.created_at >= month_start_dt)
        .group_by(CostLedgerEntry.provider, CostLedgerEntry.category, CostLedgerEntry.status)
        .order_by(CostLedgerEntry.provider)
    ).all()
    committed = _ledger_sum(db, month_start_dt, tuple(CostCategory))
    published_count = db.scalar(
        select(func.count(PublishedMedia.id)).where(PublishedMedia.published_at >= month_start_dt)
    ) or 0
    views = _metric_total(db, "views")
    failures = db.scalar(
        select(func.count()).where(CostLedgerEntry.succeeded.is_(False), CostLedgerEntry.created_at >= month_start_dt)
    )
    return {
        "month": month.isoformat(),
        "budget": {
            "monthly_limit_usd": _f(budget.monthly_limit_usd) if budget else None,
            "per_video_limit_usd": _f(budget.per_video_limit_usd) if budget else None,
            "research_credit_limit": budget.research_credit_limit if budget else None,
        },
        "committed_usd": float(committed),
        "by_provider": [
            {"provider": p, "category": c.value, "status": s.value, "amount_usd": _f(a), "units": _f(u)}
            for p, c, s, a, u in by_provider
        ],
        "generation_failures": failures,
        "cost_per_published_reel_usd": float(committed) / published_count if published_count else None,
        "cost_per_1000_views_usd": (float(committed) / views["value"] * 1000)
        if views["available"] and views["value"] else None,
    }


_INTEGRATIONS = {
    "anthropic": ("Anthropic API", "anthropic_configured", 4),
    "hasdata": ("HasData Instagram research", "hasdata_configured", 3),
    "meta_instagram": ("Instagram (Meta) publishing & insights", "meta_configured", 6),
    "storage": ("Media storage (R2/S3)", "storage_configured", 5),
}


@router.get("/integrations")
def integrations(_: Auth, db: DbSession) -> dict[str, Any]:
    settings = get_settings()
    stored = {i.provider: i for i in db.scalars(select(Integration))}
    out = []
    for key, (label, flag, stage) in _INTEGRATIONS.items():
        rec = stored.get(key)
        configured = bool(getattr(settings, flag))
        status_value = rec.status if rec else (
            IntegrationStatus.CONFIGURED if configured else IntegrationStatus.NOT_CONFIGURED)
        out.append({
            "provider": key, "label": label, "implemented_in_stage": stage,
            "credentials_present": configured, "status": status_value.value,
            "account_ref": rec.account_ref if rec else None,
            "last_checked_at": rec.last_checked_at.isoformat() if rec and rec.last_checked_at else None,
            "last_error": rec.last_error if rec else None,
        })
    return {"items": out, "note": "'connected' is shown only after a successful live check."}


@router.get("/logs/jobs")
def job_logs(_: Auth, db: DbSession, status: JobStatus | None = None,
             limit: int = Query(100, le=500)) -> dict[str, Any]:
    q = select(JobRun).order_by(JobRun.created_at.desc()).limit(limit)
    if status:
        q = q.where(JobRun.status == status)
    return {"items": [
        {"id": str(j.id), "job_type": j.job_type, "idempotency_key": j.idempotency_key, "status": j.status.value,
         "attempts": j.attempts, "error": j.error, "created_at": j.created_at.isoformat(),
         "started_at": j.started_at.isoformat() if j.started_at else None,
         "finished_at": j.finished_at.isoformat() if j.finished_at else None}
        for j in db.scalars(q)
    ]}


@router.get("/logs/audit")
def audit_logs(_: Auth, db: DbSession, limit: int = Query(100, le=500)) -> dict[str, Any]:
    return {"items": [
        {"id": str(a.id), "actor": a.actor, "action": a.action, "before": a.before, "after": a.after, "ip": a.ip,
         "created_at": a.created_at.isoformat()}
        for a in db.scalars(select(AuditLog).order_by(AuditLog.created_at.desc()).limit(limit))
    ]}


@router.get("/production/errors")
def production_errors(_: Auth, db: DbSession) -> dict[str, Any]:
    items = db.scalars(
        select(ContentItem).where(ContentItem.last_error.is_not(None)).order_by(ContentItem.updated_at.desc()).limit(100)
    ).all()
    jobs = db.scalars(
        select(JobRun).where(JobRun.status == JobStatus.FAILED).order_by(JobRun.created_at.desc()).limit(100)
    ).all()
    return {
        "content": [_content_row(c) for c in items],
        "jobs": [{"job_type": j.job_type, "idempotency_key": j.idempotency_key, "error": j.error,
                  "created_at": j.created_at.isoformat()} for j in jobs],
    }
