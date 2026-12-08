"""Typed application settings.

Environment variables configure *deployment* facts (URLs, keys, hard ceilings). Day-to-day controls
(selected mode, kill switch, pause, timezone, daily target, pillars) live in the database and are edited
from the dashboard; the values here are only their initial defaults.

Safety-relevant defaults:
- ``OPERATING_MODE_CEILING`` defaults to ``development``: no live publishing is possible until the
  deployment explicitly allows it *and* the owner activates autonomous mode in the dashboard.
- Budgets default to ``None``: paid generation is refused until the owner sets a limit.
"""

from __future__ import annotations

from datetime import time
from decimal import Decimal
from enum import StrEnum
from functools import lru_cache
from typing import Literal
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pydantic import Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

INSECURE_DEFAULT_SECRET = "change-me-in-production"  # noqa: S105 - sentinel, rejected outside local


class OperatingMode(StrEnum):
    """The three operating modes. Order matters: later modes are more permissive."""

    DEVELOPMENT = "development"
    TEST = "test"
    AUTONOMOUS = "autonomous"

    @property
    def rank(self) -> int:
        return _MODE_ORDER.index(self)


_MODE_ORDER: tuple[OperatingMode, ...] = (
    OperatingMode.DEVELOPMENT,
    OperatingMode.TEST,
    OperatingMode.AUTONOMOUS,
)


def effective_mode(selected: OperatingMode, ceiling: OperatingMode) -> OperatingMode:
    """The mode actually in force: the less permissive of the owner's selection and the deploy ceiling."""
    return selected if selected.rank <= ceiling.rank else ceiling


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # --- Deployment -----------------------------------------------------------------------------
    app_env: Literal["local", "staging", "production"] = "local"
    public_base_url: str = "http://localhost:3000"
    operating_mode_ceiling: OperatingMode = OperatingMode.DEVELOPMENT

    secret_key: SecretStr = SecretStr(INSECURE_DEFAULT_SECRET)
    token_encryption_key: SecretStr | None = None

    database_url: str = "postgresql+psycopg://growth:growth@localhost:5432/growth"
    redis_url: str = "redis://localhost:6379/0"

    # --- Scheduling defaults (editable in dashboard) -----------------------------------------------
    default_timezone: str = "Asia/Kolkata"
    default_daily_reel_target: int = Field(default=5, ge=0)
    max_daily_reel_target: int = Field(default=10, ge=1, le=50)

    # --- Budgets (None = paid work refused) --------------------------------------------------------
    monthly_budget_usd: Decimal | None = Field(default=None, ge=0)
    per_video_budget_usd: Decimal | None = Field(default=None, ge=0)
    research_monthly_credit_limit: int | None = Field(default=None, ge=0)

    # --- Anthropic ---------------------------------------------------------------------------------
    anthropic_api_key: SecretStr | None = None
    anthropic_default_model: str = "claude-opus-5-5"

    # --- HasData (research) ------------------------------------------------------------------------
    hasdata_api_key: SecretStr | None = None
    hasdata_mcp_url: str = "https://mcp.hasdata.com/mcp?apis=instagram"
    # HasData does not report credits per call through MCP, and its public pages disagree (5 vs 10 credits
    # for Instagram). Each call reserves this estimate against the monthly credit limit.
    hasdata_credits_per_call: int = Field(default=10, ge=1)
    hasdata_usd_per_credit: Decimal | None = Field(default=None, ge=0)  # plan price / plan credits, optional
    hasdata_timeout_seconds: float = Field(default=90, gt=0)

    # --- Research engine ---------------------------------------------------------------------------
    research_local_time: time = time(6, 0)  # daily research run, in the scheduling timezone
    research_max_calls_per_run: int = Field(default=20, ge=1, le=500)
    research_cache_hours_account: int = Field(default=12, ge=1)
    research_cache_hours_keyword: int = Field(default=12, ge=1)
    research_cache_hours_trending: int = Field(default=6, ge=1)

    # --- Meta / Instagram --------------------------------------------------------------------------
    meta_app_id: str | None = None
    meta_app_secret: SecretStr | None = None
    meta_redirect_uri: str | None = None
    meta_graph_api_version: str | None = None  # pinned in Stage 6 from current Meta docs

    # --- Object storage (Cloudflare R2 / S3-compatible) -------------------------------------------
    s3_endpoint_url: str | None = None
    s3_bucket: str | None = None
    s3_access_key_id: SecretStr | None = None
    s3_secret_access_key: SecretStr | None = None
    media_public_base_url: str | None = None

    # --- Logging -----------------------------------------------------------------------------------
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    log_json: bool = True

    @field_validator("default_timezone")
    @classmethod
    def _valid_timezone(cls, value: str) -> str:
        try:
            ZoneInfo(value)
        except (ZoneInfoNotFoundError, ValueError) as exc:
            raise ValueError(f"unknown IANA timezone: {value!r}") from exc
        return value

    @field_validator("media_public_base_url")
    @classmethod
    def _https_media(cls, value: str | None) -> str | None:
        # Instagram fetches media from this URL; it must be publicly reachable over HTTPS.
        if value is not None and not value.startswith("https://"):
            raise ValueError("MEDIA_PUBLIC_BASE_URL must be an https:// URL")
        return value

    @model_validator(mode="after")
    def _cross_field_checks(self) -> Settings:
        if self.default_daily_reel_target > self.max_daily_reel_target:
            raise ValueError("DEFAULT_DAILY_REEL_TARGET exceeds MAX_DAILY_REEL_TARGET")
        if self.app_env != "local":
            if self.secret_key.get_secret_value() == INSECURE_DEFAULT_SECRET:
                raise ValueError("SECRET_KEY must be set outside the local environment")
            if len(self.secret_key.get_secret_value()) < 32:
                raise ValueError("SECRET_KEY must be at least 32 characters")
            if self.token_encryption_key is None:
                raise ValueError("TOKEN_ENCRYPTION_KEY must be set outside the local environment")
        return self

    # Convenience flags used by guards; they report configuration, not connectivity.
    @property
    def anthropic_configured(self) -> bool:
        return self.anthropic_api_key is not None

    @property
    def hasdata_configured(self) -> bool:
        return self.hasdata_api_key is not None

    @property
    def meta_configured(self) -> bool:
        return all(
            (self.meta_app_id, self.meta_app_secret, self.meta_redirect_uri, self.meta_graph_api_version)
        )

    @property
    def storage_configured(self) -> bool:
        return all(
            (
                self.s3_endpoint_url,
                self.s3_bucket,
                self.s3_access_key_id,
                self.s3_secret_access_key,
                self.media_public_base_url,
            )
        )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
