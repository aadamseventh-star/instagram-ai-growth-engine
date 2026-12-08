"""Owner controls and dashboard-editable settings."""

from __future__ import annotations

from datetime import date, time
from decimal import Decimal
from typing import Any
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from fastapi import APIRouter, HTTPException, Request, status
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from backend.api.deps import Auth, DbSession, Owner, client_ip
from backend.core.config import OperatingMode, get_settings
from backend.core.security import verify_password
from backend.domain.pillars import load_pillars
from backend.services import controls as svc
from database.base import utcnow
from database.defaults import ensure_defaults, month_start
from database.models import AppSettings, Budget, PublishingSlot

router = APIRouter(prefix="/api", tags=["controls"])


def load_app(db: Session) -> AppSettings:
    settings = get_settings()
    today = utcnow().astimezone(ZoneInfo(settings.default_timezone)).date()
    return ensure_defaults(db, settings, today)


def _conflict(exc: svc.ControlError) -> HTTPException:
    return HTTPException(status.HTTP_409_CONFLICT, str(exc))


# --- Controls -------------------------------------------------------------------------------------


@router.get("/controls")
def get_controls(_: Auth, db: DbSession) -> dict[str, Any]:
    return svc.snapshot(load_app(db), get_settings())


class ModeRequest(BaseModel):
    mode: OperatingMode
    password: str | None = None


@router.post("/controls/mode")
def set_mode(body: ModeRequest, owner: Owner, db: DbSession, request: Request) -> dict[str, Any]:
    app, settings = load_app(db), get_settings()
    verified = body.password is not None and verify_password(owner.user.password_hash, body.password)
    try:
        svc.set_mode(db, app, settings, body.mode, user_id=owner.user.id, actor=owner.actor,
                     ip=client_ip(request), password_verified=verified)
    except svc.ControlError as exc:
        raise _conflict(exc) from exc
    return svc.snapshot(app, settings)


class KillSwitchRequest(BaseModel):
    engaged: bool
    password: str | None = None


@router.post("/controls/kill-switch")
def kill_switch(body: KillSwitchRequest, auth: Auth, db: DbSession, request: Request) -> dict[str, Any]:
    # Any authenticated user may ENGAGE the emergency stop; releasing it requires the owner's password.
    app, settings = load_app(db), get_settings()
    if not body.engaged and auth.user.role.value != "owner":
        raise HTTPException(status.HTTP_403_FORBIDDEN, "owner role required")
    verified = body.password is not None and verify_password(auth.user.password_hash, body.password)
    try:
        mirrored = svc.set_kill_switch(db, app, settings, body.engaged, user_id=auth.user.id, actor=auth.actor,
                                       ip=client_ip(request), password_verified=verified)
    except svc.ControlError as exc:
        raise _conflict(exc) from exc
    return {**svc.snapshot(app, settings), "redis_mirror_updated": mirrored}


class ToggleRequest(BaseModel):
    value: bool


@router.post("/controls/publishing-paused")
def publishing_paused(body: ToggleRequest, owner: Owner, db: DbSession, request: Request) -> dict[str, Any]:
    app, settings = load_app(db), get_settings()
    try:
        svc.set_publishing_paused(db, app, settings, body.value, user_id=owner.user.id, actor=owner.actor,
                                  ip=client_ip(request))
    except svc.ControlError as exc:
        raise _conflict(exc) from exc
    return svc.snapshot(app, settings)


@router.post("/controls/automation-running")
def automation_running(body: ToggleRequest, owner: Owner, db: DbSession, request: Request) -> dict[str, Any]:
    app, settings = load_app(db), get_settings()
    try:
        svc.set_automation_running(db, app, settings, body.value, user_id=owner.user.id, actor=owner.actor,
                                   ip=client_ip(request))
    except svc.ControlError as exc:
        raise _conflict(exc) from exc
    return svc.snapshot(app, settings)


# --- Settings -------------------------------------------------------------------------------------


class SlotModel(BaseModel):
    position: int = Field(ge=1, le=20)
    local_time: time
    weekday_mask: int = Field(default=0b1111111, ge=1, le=0b1111111)
    enabled: bool = True


def _settings_payload(db: Session, app: AppSettings) -> dict[str, Any]:
    pillars = load_pillars()
    enabled = set(app.enabled_pillars) if app.enabled_pillars is not None else None
    slots = db.scalars(select(PublishingSlot).order_by(PublishingSlot.position)).all()
    return {
        "timezone": app.timezone,
        "daily_reel_target": app.daily_reel_target,
        "max_daily_reel_target": get_settings().max_daily_reel_target,
        "pillars": [
            {"key": p.key, "name": p.name, "enabled": enabled is None or p.key in enabled,
             "sub_topics": p.sub_topics, "max_per_day": p.max_per_day}
            for p in pillars.pillars
        ],
        "slots": [SlotModel.model_validate(s, from_attributes=True).model_dump(mode="json") for s in slots],
    }


@router.get("/settings")
def get_app_settings(_: Auth, db: DbSession) -> dict[str, Any]:
    return _settings_payload(db, load_app(db))


class SettingsUpdate(BaseModel):
    timezone: str | None = None
    daily_reel_target: int | None = Field(default=None, ge=0)
    enabled_pillars: list[str] | None = None

    @field_validator("timezone")
    @classmethod
    def _tz(cls, value: str | None) -> str | None:
        if value is not None:
            try:
                ZoneInfo(value)
            except (ZoneInfoNotFoundError, ValueError) as exc:
                raise ValueError(f"unknown IANA timezone: {value!r}") from exc
        return value


@router.put("/settings")
def update_settings(body: SettingsUpdate, owner: Owner, db: DbSession, request: Request) -> dict[str, Any]:
    app = load_app(db)
    before = _settings_payload(db, app)
    if body.daily_reel_target is not None:
        if body.daily_reel_target > get_settings().max_daily_reel_target:
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "daily target exceeds MAX_DAILY_REEL_TARGET")
        app.daily_reel_target = body.daily_reel_target
    if body.timezone is not None:
        app.timezone = body.timezone
    if body.enabled_pillars is not None:
        known = {p.key for p in load_pillars().pillars}
        unknown = set(body.enabled_pillars) - known
        if unknown:
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, f"unknown pillars: {sorted(unknown)}")
        app.enabled_pillars = sorted(set(body.enabled_pillars))
    db.flush()
    after = _settings_payload(db, app)
    svc.audit(db, actor=owner.actor, action="settings.update", before=before, after=after, user_id=owner.user.id,
              ip=client_ip(request))
    return after


@router.put("/settings/slots")
def replace_slots(slots: list[SlotModel], owner: Owner, db: DbSession, request: Request) -> dict[str, Any]:
    if len(slots) > 20:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "at most 20 slots")
    if len({s.position for s in slots}) != len(slots) or len({s.local_time for s in slots}) != len(slots):
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "slot positions and times must be unique")
    app = load_app(db)
    before = _settings_payload(db, app)
    db.execute(delete(PublishingSlot))
    for s in slots:
        db.add(PublishingSlot(**s.model_dump()))
    db.flush()
    after = _settings_payload(db, app)
    svc.audit(db, actor=owner.actor, action="settings.slots", before={"slots": before["slots"]},
              after={"slots": after["slots"]}, user_id=owner.user.id, ip=client_ip(request))
    return after


# --- Budgets --------------------------------------------------------------------------------------


class BudgetModel(BaseModel):
    period_month: date | None = None
    monthly_limit_usd: Decimal | None = Field(default=None, ge=0)
    per_video_limit_usd: Decimal | None = Field(default=None, ge=0)
    research_credit_limit: int | None = Field(default=None, ge=0)


def _current_budget(db: Session, app: AppSettings) -> Budget:
    today = utcnow().astimezone(ZoneInfo(app.timezone)).date()
    budget = db.scalar(select(Budget).where(Budget.period_month == month_start(today)))
    assert budget is not None  # created by ensure_defaults  # noqa: S101
    return budget


@router.get("/budgets/current", response_model=BudgetModel)
def get_budget(_: Auth, db: DbSession) -> Budget:
    return _current_budget(db, load_app(db))


@router.put("/budgets/current", response_model=BudgetModel)
def update_budget(body: BudgetModel, owner: Owner, db: DbSession, request: Request) -> Budget:
    budget = _current_budget(db, load_app(db))
    before = BudgetModel.model_validate(budget, from_attributes=True).model_dump(mode="json")
    budget.monthly_limit_usd = body.monthly_limit_usd
    budget.per_video_limit_usd = body.per_video_limit_usd
    budget.research_credit_limit = body.research_credit_limit
    db.flush()
    after = BudgetModel.model_validate(budget, from_attributes=True).model_dump(mode="json")
    svc.audit(db, actor=owner.actor, action="budget.update", before=before, after=after, user_id=owner.user.id,
              ip=client_ip(request))
    return budget
