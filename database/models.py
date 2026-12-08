"""ORM models. Schema reference: docs/ARCHITECTURE.md §6.

Conventions: UUIDv7 primary keys; timezone-aware timestamps; money as NUMERIC(12,4) USD;
metric columns nullable where NULL means "not available" (never zero-filled).
"""

from __future__ import annotations

import uuid
from datetime import date, datetime, time
from decimal import Decimal
from typing import Any

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    Date,
    Float,
    ForeignKey,
    Index,
    Integer,
    LargeBinary,
    Numeric,
    SmallInteger,
    String,
    Text,
    Time,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.core.config import OperatingMode
from backend.domain.content_state import ContentStatus
from database.base import Base, IdMixin, TimestampMixin, str_enum
from database.enums import (
    AssetKind,
    ClaimType,
    ClaimVerdict,
    CostCategory,
    IntegrationStatus,
    JobStatus,
    LedgerStatus,
    ObservationKind,
    RenderStatus,
    ReportKind,
    SeedKind,
    SourceTier,
    UserRole,
)

Money = Numeric(12, 4)

# ------------------------------------------------------------------------------------------------
# Accounts, controls, audit
# ------------------------------------------------------------------------------------------------


class User(IdMixin, TimestampMixin, Base):
    __tablename__ = "users"
    email: Mapped[str] = mapped_column(String(320), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[UserRole] = mapped_column(str_enum(UserRole), default=UserRole.OWNER)
    is_active: Mapped[bool] = mapped_column(default=True)
    last_login_at: Mapped[datetime | None]


class UserSession(IdMixin, TimestampMixin, Base):
    __tablename__ = "user_sessions"
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    token_hash: Mapped[bytes] = mapped_column(LargeBinary(32), unique=True)  # SHA-256 of cookie token
    csrf_token: Mapped[str] = mapped_column(String(64))
    expires_at: Mapped[datetime]
    revoked_at: Mapped[datetime | None]
    ip: Mapped[str | None] = mapped_column(String(64))
    user_agent: Mapped[str | None] = mapped_column(String(512))
    user: Mapped[User] = relationship()


class LoginAttempt(IdMixin, TimestampMixin, Base):
    __tablename__ = "login_attempts"
    email: Mapped[str] = mapped_column(String(320), index=True)
    ip: Mapped[str | None] = mapped_column(String(64), index=True)
    succeeded: Mapped[bool]


class AppSettings(TimestampMixin, Base):
    """Singleton row (id = 1) holding dashboard-controlled runtime state."""

    __tablename__ = "app_settings"
    __table_args__ = (CheckConstraint("id = 1", name="singleton"),)
    id: Mapped[int] = mapped_column(SmallInteger, primary_key=True, default=1)
    selected_mode: Mapped[OperatingMode] = mapped_column(
        str_enum(OperatingMode), default=OperatingMode.DEVELOPMENT
    )
    autonomous_activated_at: Mapped[datetime | None]
    autonomous_activated_by: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id"))
    kill_switch_engaged: Mapped[bool] = mapped_column(default=False)
    publishing_paused: Mapped[bool] = mapped_column(default=False)
    automation_running: Mapped[bool] = mapped_column(default=False)
    timezone: Mapped[str] = mapped_column(String(64))
    daily_reel_target: Mapped[int] = mapped_column(SmallInteger)
    enabled_pillars: Mapped[list[str] | None] = mapped_column(ARRAY(String(64)))  # NULL = all enabled
    scheduler_heartbeat_at: Mapped[datetime | None]


class PublishingSlot(IdMixin, TimestampMixin, Base):
    __tablename__ = "publishing_slots"
    position: Mapped[int] = mapped_column(SmallInteger, unique=True)
    local_time: Mapped[time] = mapped_column(Time)
    weekday_mask: Mapped[int] = mapped_column(SmallInteger, default=0b1111111)  # bit 0 = Monday
    enabled: Mapped[bool] = mapped_column(default=True)


class AuditLog(IdMixin, TimestampMixin, Base):
    __tablename__ = "audit_log"
    actor_user_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id"))
    actor: Mapped[str] = mapped_column(String(64))  # "user:<email>" or "system:<component>"
    action: Mapped[str] = mapped_column(String(64), index=True)
    before: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    after: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    ip: Mapped[str | None] = mapped_column(String(64))


# ------------------------------------------------------------------------------------------------
# Research and topic selection
# ------------------------------------------------------------------------------------------------


class ResearchSeed(IdMixin, TimestampMixin, Base):
    """An owner-chosen public account or keyword that the research run collects, per pillar."""

    __tablename__ = "research_seeds"
    pillar: Mapped[str] = mapped_column(String(64), index=True)
    kind: Mapped[SeedKind] = mapped_column(str_enum(SeedKind, length=16))
    value: Mapped[str] = mapped_column(String(128))  # handle without "@", or keyword without "#"
    enabled: Mapped[bool] = mapped_column(default=True)
    priority: Mapped[int] = mapped_column(SmallInteger, default=0)  # higher is collected first
    last_collected_at: Mapped[datetime | None]
    last_error: Mapped[str | None] = mapped_column(Text)
    __table_args__ = (UniqueConstraint("kind", "value", name="uq_research_seeds_kind_value"),)


class ResearchSource(IdMixin, TimestampMixin, Base):
    """Raw cached response from a research provider call."""

    __tablename__ = "research_sources"
    provider: Mapped[str] = mapped_column(String(64))
    tool: Mapped[str] = mapped_column(String(128))
    request_fingerprint: Mapped[str] = mapped_column(String(64), index=True)
    request_args: Mapped[dict[str, Any]] = mapped_column(JSONB)
    response_json: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    fetched_at: Mapped[datetime]
    expires_at: Mapped[datetime]
    credits_used: Mapped[Decimal | None] = mapped_column(Numeric(12, 4))
    error: Mapped[str | None] = mapped_column(Text)


class ResearchObservation(IdMixin, TimestampMixin, Base):
    """One fact observed in public research data. Metrics are NULL when the response did not contain them."""

    __tablename__ = "research_observations"
    source_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("research_sources.id"), index=True)
    seed_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("research_seeds.id"), index=True)
    kind: Mapped[ObservationKind] = mapped_column(str_enum(ObservationKind, length=32), default=ObservationKind.REEL)
    external_id: Mapped[str | None] = mapped_column(String(64))  # Reel shortcode when present
    owner_handle: Mapped[str | None] = mapped_column(String(128))
    posted_at: Mapped[datetime | None]
    hashtags: Mapped[list[str] | None] = mapped_column(ARRAY(String(128)))
    position: Mapped[int | None] = mapped_column(SmallInteger)  # rank on a popular/trending page
    source_url: Mapped[str] = mapped_column(Text)
    research_date: Mapped[date] = mapped_column(Date, index=True)
    topic: Mapped[str] = mapped_column(Text)
    hook: Mapped[str | None] = mapped_column(Text)
    views: Mapped[int | None] = mapped_column(BigInteger)
    likes: Mapped[int | None] = mapped_column(BigInteger)
    comments: Mapped[int | None] = mapped_column(BigInteger)
    category: Mapped[str | None] = mapped_column(String(128))
    pillar: Mapped[str | None] = mapped_column(String(64), index=True)
    observed_pattern: Mapped[str | None] = mapped_column(Text)
    confidence: Mapped[float] = mapped_column(Float)
    __table_args__ = (
        CheckConstraint("confidence >= 0 AND confidence <= 1", name="confidence_range"),
        UniqueConstraint("kind", "source_url", "research_date", name="uq_research_observations_daily"),
    )


class ScoringWeights(IdMixin, TimestampMixin, Base):
    __tablename__ = "scoring_weights"
    version: Mapped[int] = mapped_column(Integer, unique=True)
    weights: Mapped[dict[str, float]] = mapped_column(JSONB)
    reason: Mapped[str] = mapped_column(Text)
    created_by: Mapped[str] = mapped_column(String(64))  # "system" or "user:<email>"


class DailyPlan(IdMixin, TimestampMixin, Base):
    __tablename__ = "daily_plans"
    plan_date: Mapped[date] = mapped_column(Date, unique=True)
    timezone: Mapped[str] = mapped_column(String(64))
    target_count: Mapped[int] = mapped_column(SmallInteger)
    notes: Mapped[str | None] = mapped_column(Text)


class TopicCandidate(IdMixin, TimestampMixin, Base):
    __tablename__ = "topic_candidates"
    plan_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("daily_plans.id", ondelete="CASCADE"), index=True)
    title: Mapped[str] = mapped_column(Text)
    pillar: Mapped[str] = mapped_column(String(64))
    sub_topic: Mapped[str | None] = mapped_column(String(128))
    rationale: Mapped[str | None] = mapped_column(Text)
    evidence_observation_ids: Mapped[list[uuid.UUID]] = mapped_column(ARRAY(UUID(as_uuid=True)))
    rank: Mapped[int | None] = mapped_column(SmallInteger)
    selected: Mapped[bool] = mapped_column(default=False)
    exclusion_reason: Mapped[str | None] = mapped_column(Text)


class TopicScore(IdMixin, TimestampMixin, Base):
    __tablename__ = "topic_scores"
    candidate_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("topic_candidates.id", ondelete="CASCADE"), unique=True
    )
    weights_version: Mapped[int] = mapped_column(Integer)
    curiosity: Mapped[float]
    relevance: Mapped[float]
    novelty: Mapped[float]
    emotional_appeal: Mapped[float]
    share_potential: Mapped[float]
    visual_potential: Mapped[float]
    factual_confidence: Mapped[float]
    competition: Mapped[float]
    total: Mapped[float]
    explanation: Mapped[dict[str, str]] = mapped_column(JSONB)


# ------------------------------------------------------------------------------------------------
# Content
# ------------------------------------------------------------------------------------------------


class ContentItem(IdMixin, TimestampMixin, Base):
    __tablename__ = "content_items"
    content_key: Mapped[str] = mapped_column(String(128), unique=True)  # idempotency key
    plan_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("daily_plans.id"), index=True)
    candidate_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("topic_candidates.id"))
    pillar: Mapped[str] = mapped_column(String(64), index=True)
    topic: Mapped[str] = mapped_column(Text)
    status: Mapped[ContentStatus] = mapped_column(
        str_enum(ContentStatus), default=ContentStatus.PLANNED, index=True
    )
    slot_at: Mapped[datetime | None] = mapped_column(index=True)
    duration_s: Mapped[float | None]
    final_asset_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("assets.id", use_alter=True))
    last_error: Mapped[str | None] = mapped_column(Text)


class ContentEvent(IdMixin, TimestampMixin, Base):
    __tablename__ = "content_events"
    content_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("content_items.id", ondelete="CASCADE"), index=True)
    from_status: Mapped[ContentStatus | None] = mapped_column(str_enum(ContentStatus, name="from_status"))
    to_status: Mapped[ContentStatus] = mapped_column(str_enum(ContentStatus, name="to_status"))
    actor: Mapped[str] = mapped_column(String(64))
    reason: Mapped[str | None] = mapped_column(Text)


class FactClaim(IdMixin, TimestampMixin, Base):
    __tablename__ = "fact_claims"
    content_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("content_items.id", ondelete="CASCADE"), index=True)
    claim_text: Mapped[str] = mapped_column(Text)
    claim_type: Mapped[ClaimType] = mapped_column(str_enum(ClaimType))
    verdict: Mapped[ClaimVerdict] = mapped_column(str_enum(ClaimVerdict), default=ClaimVerdict.PENDING)
    notes: Mapped[str | None] = mapped_column(Text)


class Citation(IdMixin, TimestampMixin, Base):
    __tablename__ = "citations"
    claim_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("fact_claims.id", ondelete="CASCADE"), index=True)
    url: Mapped[str] = mapped_column(Text)
    publisher: Mapped[str | None] = mapped_column(String(256))
    title: Mapped[str | None] = mapped_column(Text)
    published_at: Mapped[date | None] = mapped_column(Date)
    accessed_at: Mapped[datetime]
    quoted_excerpt: Mapped[str | None] = mapped_column(Text)
    source_tier: Mapped[SourceTier] = mapped_column(str_enum(SourceTier))


class Script(IdMixin, TimestampMixin, Base):
    __tablename__ = "scripts"
    __table_args__ = (UniqueConstraint("content_id", "version"),)
    content_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("content_items.id", ondelete="CASCADE"), index=True)
    version: Mapped[int] = mapped_column(SmallInteger)
    hook: Mapped[str] = mapped_column(Text)
    voiceover: Mapped[str] = mapped_column(Text)
    caption: Mapped[str] = mapped_column(Text)
    hashtags: Mapped[list[str]] = mapped_column(ARRAY(String(100)))
    cover_title: Mapped[str] = mapped_column(String(200))
    cta: Mapped[str | None] = mapped_column(Text)
    sound_notes: Mapped[str | None] = mapped_column(Text)
    model: Mapped[str] = mapped_column(String(64))
    prompt_hash: Mapped[str] = mapped_column(String(64))


class StoryboardScene(IdMixin, TimestampMixin, Base):
    __tablename__ = "storyboard_scenes"
    __table_args__ = (UniqueConstraint("script_id", "index"),)
    script_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("scripts.id", ondelete="CASCADE"), index=True)
    index: Mapped[int] = mapped_column(SmallInteger)
    start_s: Mapped[float]
    end_s: Mapped[float]
    narration: Mapped[str | None] = mapped_column(Text)
    on_screen_text: Mapped[str | None] = mapped_column(Text)
    visual_prompt: Mapped[str] = mapped_column(Text)
    asset_strategy: Mapped[str] = mapped_column(String(64))  # e.g. generated_video, stock, motion_graphic


class AssetLicence(IdMixin, TimestampMixin, Base):
    __tablename__ = "asset_licences"
    provider: Mapped[str] = mapped_column(String(64))
    licence_type: Mapped[str] = mapped_column(String(128))
    licence_url: Mapped[str | None] = mapped_column(Text)
    proof: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    attribution_required: Mapped[bool] = mapped_column(default=False)
    attribution_text: Mapped[str | None] = mapped_column(Text)
    commercial_use_ok: Mapped[bool]


class Asset(IdMixin, TimestampMixin, Base):
    __tablename__ = "assets"
    content_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("content_items.id", ondelete="CASCADE"), index=True)
    scene_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("storyboard_scenes.id"))
    kind: Mapped[AssetKind] = mapped_column(str_enum(AssetKind))
    provider: Mapped[str] = mapped_column(String(64))
    storage_key: Mapped[str | None] = mapped_column(Text)
    sha256: Mapped[str | None] = mapped_column(String(64), index=True)
    cache_key: Mapped[str | None] = mapped_column(String(64), index=True)  # prompt+params hash for reuse
    duration_s: Mapped[float | None]
    width: Mapped[int | None]
    height: Mapped[int | None]
    licence_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("asset_licences.id"))
    error: Mapped[str | None] = mapped_column(Text)


class RenderJob(IdMixin, TimestampMixin, Base):
    __tablename__ = "render_jobs"
    __table_args__ = (UniqueConstraint("content_id", "attempt"),)
    content_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("content_items.id", ondelete="CASCADE"), index=True)
    attempt: Mapped[int] = mapped_column(SmallInteger)
    status: Mapped[RenderStatus] = mapped_column(str_enum(RenderStatus), default=RenderStatus.QUEUED)
    ffmpeg_cmd_hash: Mapped[str | None] = mapped_column(String(64))
    output_asset_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("assets.id"))
    logs_key: Mapped[str | None] = mapped_column(Text)
    error: Mapped[str | None] = mapped_column(Text)


class QcReport(IdMixin, TimestampMixin, Base):
    __tablename__ = "qc_reports"
    content_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("content_items.id", ondelete="CASCADE"), index=True)
    render_job_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("render_jobs.id"))
    passed: Mapped[bool]
    checks: Mapped[list[dict[str, Any]]] = mapped_column(JSONB)  # [{name, passed, measured, threshold}]


# ------------------------------------------------------------------------------------------------
# Publishing and analytics
# ------------------------------------------------------------------------------------------------


class PublishAttempt(IdMixin, TimestampMixin, Base):
    __tablename__ = "publish_attempts"
    __table_args__ = (UniqueConstraint("content_id", "attempt"),)
    content_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("content_items.id", ondelete="CASCADE"), index=True)
    attempt: Mapped[int] = mapped_column(SmallInteger)
    container_id: Mapped[str | None] = mapped_column(String(64))
    container_status: Mapped[str | None] = mapped_column(String(32))
    ig_media_id: Mapped[str | None] = mapped_column(String(64))
    error_code: Mapped[int | None]
    error_subcode: Mapped[int | None]
    error_message: Mapped[str | None] = mapped_column(Text)
    response_json: Mapped[dict[str, Any] | None] = mapped_column(JSONB)


class PublishedMedia(IdMixin, TimestampMixin, Base):
    __tablename__ = "published_media"
    content_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("content_items.id"), unique=True)
    ig_media_id: Mapped[str] = mapped_column(String(64), unique=True)
    permalink: Mapped[str | None] = mapped_column(Text)
    published_at: Mapped[datetime] = mapped_column(index=True)
    caption_sha256: Mapped[str] = mapped_column(String(64))


class InsightSnapshot(IdMixin, TimestampMixin, Base):
    """Long format: one row per metric per capture, so new metrics need no migration."""

    __tablename__ = "insight_snapshots"
    __table_args__ = (
        UniqueConstraint("published_media_id", "age_bucket", "metric_name"),
        Index("ix_insight_snapshots_metric_captured", "metric_name", "captured_at"),
    )
    published_media_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("published_media.id", ondelete="CASCADE"), index=True
    )
    captured_at: Mapped[datetime]
    age_bucket: Mapped[str] = mapped_column(String(8))  # 1h, 6h, 24h, 72h, 7d, 28d
    metric_name: Mapped[str] = mapped_column(String(64))
    value: Mapped[float | None]  # NULL with available=false when the API does not provide the metric
    available: Mapped[bool]


class AccountSnapshot(IdMixin, TimestampMixin, Base):
    __tablename__ = "account_snapshots"
    captured_at: Mapped[datetime] = mapped_column(index=True)
    followers_count: Mapped[int | None] = mapped_column(BigInteger)
    media_count: Mapped[int | None] = mapped_column(BigInteger)


# ------------------------------------------------------------------------------------------------
# Costs, integrations, jobs, reports
# ------------------------------------------------------------------------------------------------


class Budget(IdMixin, TimestampMixin, Base):
    __tablename__ = "budgets"
    period_month: Mapped[date] = mapped_column(Date, unique=True)  # first day of month
    monthly_limit_usd: Mapped[Decimal | None] = mapped_column(Money)
    per_video_limit_usd: Mapped[Decimal | None] = mapped_column(Money)
    research_credit_limit: Mapped[int | None]


class CostLedgerEntry(IdMixin, TimestampMixin, Base):
    __tablename__ = "cost_ledger"
    provider: Mapped[str] = mapped_column(String(64), index=True)
    category: Mapped[CostCategory] = mapped_column(str_enum(CostCategory))
    content_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("content_items.id"), index=True)
    units: Mapped[Decimal | None] = mapped_column(Numeric(18, 4))
    unit: Mapped[str | None] = mapped_column(String(32))  # tokens, credits, seconds, images
    amount_usd: Mapped[Decimal] = mapped_column(Money)
    status: Mapped[LedgerStatus] = mapped_column(str_enum(LedgerStatus))
    external_ref: Mapped[str | None] = mapped_column(String(256))
    succeeded: Mapped[bool | None]  # generation outcome, for failure tracking


class Integration(IdMixin, TimestampMixin, Base):
    __tablename__ = "integrations"
    provider: Mapped[str] = mapped_column(String(64), unique=True)
    status: Mapped[IntegrationStatus] = mapped_column(
        str_enum(IntegrationStatus), default=IntegrationStatus.NOT_CONFIGURED
    )
    encrypted_credentials: Mapped[bytes | None] = mapped_column(LargeBinary)
    account_ref: Mapped[str | None] = mapped_column(String(128))  # e.g. IG user id / username
    scopes: Mapped[list[str] | None] = mapped_column(ARRAY(String(128)))
    expires_at: Mapped[datetime | None]
    last_checked_at: Mapped[datetime | None]
    last_error: Mapped[str | None] = mapped_column(Text)


class JobRun(IdMixin, TimestampMixin, Base):
    __tablename__ = "job_runs"
    job_type: Mapped[str] = mapped_column(String(64), index=True)
    idempotency_key: Mapped[str] = mapped_column(String(200), unique=True)
    status: Mapped[JobStatus] = mapped_column(str_enum(JobStatus), default=JobStatus.QUEUED, index=True)
    attempts: Mapped[int] = mapped_column(SmallInteger, default=0)
    celery_task_id: Mapped[str | None] = mapped_column(String(64))
    payload: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    result: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    error: Mapped[str | None] = mapped_column(Text)
    started_at: Mapped[datetime | None]
    finished_at: Mapped[datetime | None]
    lease_expires_at: Mapped[datetime | None]


class Report(IdMixin, TimestampMixin, Base):
    __tablename__ = "reports"
    __table_args__ = (UniqueConstraint("kind", "period_start"),)
    kind: Mapped[ReportKind] = mapped_column(str_enum(ReportKind))
    period_start: Mapped[date] = mapped_column(Date)
    period_end: Mapped[date] = mapped_column(Date)
    body_md: Mapped[str] = mapped_column(Text)
    data: Mapped[dict[str, Any]] = mapped_column(JSONB)


__all__ = [
    "AccountSnapshot", "AppSettings", "Asset", "AssetLicence", "AuditLog", "Budget", "Citation",
    "ContentEvent", "ContentItem", "CostLedgerEntry", "DailyPlan", "FactClaim", "InsightSnapshot",
    "Integration", "JobRun", "LoginAttempt", "PublishAttempt", "PublishedMedia", "PublishingSlot",
    "QcReport", "RenderJob", "Report", "ResearchObservation", "ResearchSource", "Script",
    "ScoringWeights", "StoryboardScene", "TopicCandidate", "TopicScore", "User", "UserSession",
]
