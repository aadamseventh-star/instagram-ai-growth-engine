"""Owner controls: operating mode, kill switch, publishing pause, automation on/off.

Every change is written to the audit log in the same transaction as the change itself.
"""

from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy.orm import Session

from backend.core.config import OperatingMode, Settings, effective_mode
from backend.services.control_flags import mirror_kill_switch
from database.base import utcnow
from database.models import AppSettings, AuditLog


class ControlError(Exception):
    """Raised when a requested control change is not permitted."""


def snapshot(app: AppSettings, settings: Settings) -> dict[str, Any]:
    return {
        "selected_mode": app.selected_mode.value,
        "mode_ceiling": settings.operating_mode_ceiling.value,
        "effective_mode": effective_mode(app.selected_mode, settings.operating_mode_ceiling).value,
        "autonomous_activated_at": app.autonomous_activated_at.isoformat() if app.autonomous_activated_at else None,
        "kill_switch_engaged": app.kill_switch_engaged,
        "publishing_paused": app.publishing_paused,
        "automation_running": app.automation_running,
        "scheduler_heartbeat_at": app.scheduler_heartbeat_at.isoformat() if app.scheduler_heartbeat_at else None,
    }


def audit(
    db: Session,
    *,
    actor: str,
    action: str,
    before: dict[str, Any] | None,
    after: dict[str, Any] | None,
    user_id: uuid.UUID | None = None,
    ip: str | None = None,
) -> None:
    db.add(AuditLog(actor=actor, actor_user_id=user_id, action=action, before=before, after=after, ip=ip))


def set_mode(
    db: Session, app: AppSettings, settings: Settings, mode: OperatingMode, *, user_id: uuid.UUID,
    actor: str, ip: str | None, password_verified: bool,
) -> None:
    before = snapshot(app, settings)
    if mode is OperatingMode.AUTONOMOUS:
        if settings.operating_mode_ceiling is not OperatingMode.AUTONOMOUS:
            raise ControlError(
                "autonomous mode is not allowed by this deployment "
                f"(OPERATING_MODE_CEILING={settings.operating_mode_ceiling.value})"
            )
        if not password_verified:
            raise ControlError("re-enter your password to activate autonomous publishing")
        if app.kill_switch_engaged:
            raise ControlError("disengage the kill switch before activating autonomous mode")
        app.autonomous_activated_at = utcnow()
        app.autonomous_activated_by = user_id
    else:
        app.autonomous_activated_at = None
        app.autonomous_activated_by = None
    app.selected_mode = mode
    audit(db, actor=actor, action="mode.set", before=before, after=snapshot(app, settings), user_id=user_id, ip=ip)


def set_kill_switch(
    db: Session, app: AppSettings, settings: Settings, engaged: bool, *, user_id: uuid.UUID | None,
    actor: str, ip: str | None, password_verified: bool,
) -> bool:
    """Engage or release the emergency stop. Returns whether the Redis mirror was updated."""
    before = snapshot(app, settings)
    if engaged:
        app.kill_switch_engaged = True
        app.automation_running = False
        app.publishing_paused = True
        # Autonomous activation is revoked: resuming requires a fresh, deliberate owner action.
        app.autonomous_activated_at = None
        app.autonomous_activated_by = None
        if app.selected_mode is OperatingMode.AUTONOMOUS:
            app.selected_mode = OperatingMode.TEST
    else:
        if not password_verified:
            raise ControlError("re-enter your password to release the kill switch")
        app.kill_switch_engaged = False
    audit(
        db, actor=actor, action="kill_switch.engage" if engaged else "kill_switch.release",
        before=before, after=snapshot(app, settings), user_id=user_id, ip=ip,
    )
    db.flush()
    return mirror_kill_switch(engaged)


def set_publishing_paused(
    db: Session, app: AppSettings, settings: Settings, paused: bool, *, user_id: uuid.UUID, actor: str,
    ip: str | None,
) -> None:
    if not paused and app.kill_switch_engaged:
        raise ControlError("release the kill switch before resuming publishing")
    before = snapshot(app, settings)
    app.publishing_paused = paused
    audit(db, actor=actor, action="publishing.pause" if paused else "publishing.resume", before=before,
          after=snapshot(app, settings), user_id=user_id, ip=ip)


def set_automation_running(
    db: Session, app: AppSettings, settings: Settings, running: bool, *, user_id: uuid.UUID, actor: str,
    ip: str | None,
) -> None:
    if running and app.kill_switch_engaged:
        raise ControlError("release the kill switch before starting automation")
    before = snapshot(app, settings)
    app.automation_running = running
    audit(db, actor=actor, action="automation.start" if running else "automation.stop", before=before,
          after=snapshot(app, settings), user_id=user_id, ip=ip)
