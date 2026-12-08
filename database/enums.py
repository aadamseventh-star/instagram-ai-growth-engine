"""Enumerations stored in the database (values are persisted; never rename a value without a migration)."""

from __future__ import annotations

from enum import StrEnum


class UserRole(StrEnum):
    OWNER = "owner"
    VIEWER = "viewer"


class JobStatus(StrEnum):
    QUEUED = "queued"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    SKIPPED = "skipped"
    CANCELLED = "cancelled"


class ClaimType(StrEnum):
    STATISTIC = "statistic"
    DATE = "date"
    QUOTE = "quote"
    GENERAL = "general"


class ClaimVerdict(StrEnum):
    PENDING = "pending"
    SUPPORTED = "supported"
    DISPUTED = "disputed"
    UNSUPPORTED = "unsupported"


class SourceTier(StrEnum):
    PRIMARY = "primary"
    REPUTABLE = "reputable"
    OTHER = "other"


class AssetKind(StrEnum):
    VIDEO = "video"
    IMAGE = "image"
    VOICEOVER = "voiceover"
    MUSIC = "music"
    SFX = "sfx"
    MOTION_GRAPHIC = "motion_graphic"
    SUBTITLES = "subtitles"
    FINAL_RENDER = "final_render"
    COVER = "cover"


class RenderStatus(StrEnum):
    QUEUED = "queued"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"


class CostCategory(StrEnum):
    LLM = "llm"
    RESEARCH = "research"
    VIDEO = "video"
    IMAGE = "image"
    TTS = "tts"
    STOCK = "stock"
    MUSIC = "music"
    OTHER = "other"


class LedgerStatus(StrEnum):
    RESERVED = "reserved"
    COMMITTED = "committed"
    RELEASED = "released"


class IntegrationStatus(StrEnum):
    NOT_CONFIGURED = "not_configured"
    CONFIGURED = "configured"  # credentials present, not yet verified by a live call
    CONNECTED = "connected"  # verified by a successful live call (last_checked_at)
    ERROR = "error"


class ReportKind(StrEnum):
    WEEKLY = "weekly"
    MONTHLY = "monthly"


class SeedKind(StrEnum):
    ACCOUNT = "account"  # public Instagram handle -> reels tool
    KEYWORD = "keyword"  # keyword or hashtag -> popular reels tool


class ObservationKind(StrEnum):
    REEL = "reel"  # one public Reel with its public metrics
    TRENDING_KEYWORD = "trending_keyword"  # a keyword Instagram lists on its logged-out popular page
