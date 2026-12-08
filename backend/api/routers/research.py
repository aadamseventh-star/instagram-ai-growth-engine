"""Research engine controls: seeds per pillar, status and credit usage, manual run."""

from __future__ import annotations

import re
import uuid
from typing import Any
from zoneinfo import ZoneInfo

from fastapi import APIRouter, HTTPException, Request, Response, status
from pydantic import BaseModel, Field, model_validator
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError

from backend.api.deps import Auth, DbSession, Owner, client_ip
from backend.api.routers.controls import load_app
from backend.core.config import get_settings
from backend.domain.pillars import load_pillars
from backend.services import controls as svc
from database.base import utcnow, uuid7
from database.enums import SeedKind
from database.models import Budget, Integration, JobRun, ResearchObservation, ResearchSeed
from research_engine.credits import credits_used, month_bounds
from scheduler.jobs import enqueue_once, kill_switch_engaged

router = APIRouter(prefix="/api/research", tags=["research"])

RESEARCH_JOB = "research.run"
PROVIDER = "hasdata"
HANDLE_RE = re.compile(r"^[a-z0-9._]{1,30}$")  # Instagram usernames
KEYWORD_RE = re.compile(r"^[\w][\w .'&-]{0,63}$", re.UNICODE)


def _seed_json(s: ResearchSeed) -> dict[str, Any]:
    return {"id": str(s.id), "pillar": s.pillar, "kind": s.kind.value, "value": s.value, "enabled": s.enabled,
            "priority": s.priority,
            "last_collected_at": s.last_collected_at.isoformat() if s.last_collected_at else None,
            "last_error": s.last_error}


class SeedCreate(BaseModel):
    pillar: str
    kind: SeedKind
    value: str = Field(min_length=1, max_length=128)
    priority: int = Field(default=0, ge=-100, le=100)
    enabled: bool = True

    @model_validator(mode="after")
    def _normalise(self) -> SeedCreate:
        if self.kind == SeedKind.ACCOUNT:
            value = self.value.strip().lstrip("@").lower()
            if not HANDLE_RE.match(value):
                raise ValueError("an account must be a public Instagram username (letters, digits, '.', '_')")
        else:
            value = " ".join(self.value.strip().lstrip("#").lower().split())
            if not KEYWORD_RE.match(value):
                raise ValueError("a keyword must be 1-64 characters of words, spaces or - . ' &")
        self.value = value
        if self.pillar not in {p.key for p in load_pillars().pillars}:
            raise ValueError(f"unknown pillar: {self.pillar!r}")
        return self


class SeedUpdate(BaseModel):
    enabled: bool | None = None
    priority: int | None = Field(default=None, ge=-100, le=100)


@router.get("/seeds")
def list_seeds(_: Auth, db: DbSession) -> dict[str, Any]:
    seeds = db.scalars(select(ResearchSeed).order_by(ResearchSeed.pillar, ResearchSeed.kind,
                                                     ResearchSeed.priority.desc(), ResearchSeed.value))
    return {"items": [_seed_json(s) for s in seeds]}


@router.post("/seeds", status_code=status.HTTP_201_CREATED)
def create_seed(body: SeedCreate, owner: Owner, db: DbSession, request: Request) -> dict[str, Any]:
    seed = ResearchSeed(pillar=body.pillar, kind=body.kind, value=body.value, priority=body.priority,
                        enabled=body.enabled)
    db.add(seed)
    try:
        db.flush()
    except IntegrityError as exc:
        raise HTTPException(status.HTTP_409_CONFLICT, f"{body.kind.value} '{body.value}' already exists") from exc
    svc.audit(db, actor=owner.actor, action="research.seed.create", before=None, after=_seed_json(seed),
              user_id=owner.user.id, ip=client_ip(request))
    return _seed_json(seed)


def _get_seed(db: DbSession, seed_id: uuid.UUID) -> ResearchSeed:
    seed = db.get(ResearchSeed, seed_id)
    if seed is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "seed not found")
    return seed


@router.patch("/seeds/{seed_id}")
def update_seed(seed_id: uuid.UUID, body: SeedUpdate, owner: Owner, db: DbSession,
                request: Request) -> dict[str, Any]:
    seed = _get_seed(db, seed_id)
    before = _seed_json(seed)
    if body.enabled is not None:
        seed.enabled = body.enabled
    if body.priority is not None:
        seed.priority = body.priority
    db.flush()
    svc.audit(db, actor=owner.actor, action="research.seed.update", before=before, after=_seed_json(seed),
              user_id=owner.user.id, ip=client_ip(request))
    return _seed_json(seed)


@router.delete("/seeds/{seed_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_seed(seed_id: uuid.UUID, owner: Owner, db: DbSession, request: Request) -> Response:
    seed = _get_seed(db, seed_id)
    before = _seed_json(seed)
    # Observations keep their data; they just lose the link to the deleted seed.
    db.execute(update(ResearchObservation).where(ResearchObservation.seed_id == seed.id).values(seed_id=None))
    db.delete(seed)
    db.flush()
    svc.audit(db, actor=owner.actor, action="research.seed.delete", before=before, after=None,
              user_id=owner.user.id, ip=client_ip(request))
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/status")
def research_status(_: Auth, db: DbSession) -> dict[str, Any]:
    settings = get_settings()
    app = load_app(db)
    period, since = month_bounds(utcnow().astimezone(ZoneInfo(app.timezone)).date(), app.timezone)
    budget = db.scalar(select(Budget).where(Budget.period_month == period))
    integration = db.scalar(select(Integration).where(Integration.provider == PROVIDER))
    runs = db.scalars(select(JobRun).where(JobRun.job_type == RESEARCH_JOB)
                      .order_by(JobRun.created_at.desc()).limit(5)).all()
    return {
        "configured": settings.hasdata_configured,
        "integration": {
            "status": integration.status.value if integration else
            ("configured" if settings.hasdata_configured else "not_configured"),
            "last_checked_at": integration.last_checked_at.isoformat()
            if integration and integration.last_checked_at else None,
            "last_error": integration.last_error if integration else None,
        },
        "credits": {
            "used_month": float(credits_used(db, since, PROVIDER)),
            "limit_month": budget.research_credit_limit if budget else None,
            "per_call_estimate": settings.hasdata_credits_per_call,
            "note": "Estimated: HasData does not report credits per call through MCP. "
                    "Check HasData's usage page for the exact figure.",
        },
        "schedule": {"local_time": settings.research_local_time.strftime("%H:%M"), "timezone": app.timezone,
                     "automation_running": app.automation_running,
                     "max_calls_per_run": settings.research_max_calls_per_run},
        "runs": [
            {"id": str(j.id), "status": j.status.value, "trigger": (j.payload or {}).get("trigger"),
             "created_at": j.created_at.isoformat(),
             "finished_at": j.finished_at.isoformat() if j.finished_at else None,
             "error": j.error, "result": j.result}
            for j in runs
        ],
    }


class RunRequest(BaseModel):
    include_trending: bool = True


@router.post("/run", status_code=status.HTTP_202_ACCEPTED)
def run_now(body: RunRequest, owner: Owner, db: DbSession, request: Request) -> dict[str, Any]:
    settings = get_settings()
    app = load_app(db)
    if kill_switch_engaged(db):
        raise HTTPException(status.HTTP_409_CONFLICT, "kill switch engaged")
    if not settings.hasdata_configured:
        raise HTTPException(status.HTTP_409_CONFLICT, "HASDATA_API_KEY is not configured")
    period, _ = month_bounds(utcnow().astimezone(ZoneInfo(app.timezone)).date(), app.timezone)
    budget = db.scalar(select(Budget).where(Budget.period_month == period))
    if budget is None or budget.research_credit_limit is None:
        raise HTTPException(status.HTTP_409_CONFLICT,
                            "set a monthly research credit limit first (Settings → Budgets)")
    job_id = enqueue_once(db, RESEARCH_JOB, f"{RESEARCH_JOB}:manual:{uuid7()}",
                          {"trigger": "manual", "include_trending": body.include_trending})
    svc.audit(db, actor=owner.actor, action="research.run", before=None,
              after={"job_id": str(job_id), "include_trending": body.include_trending},
              user_id=owner.user.id, ip=client_ip(request))
    return {"job_id": str(job_id), "note": "Queued; the scheduler dispatches it within a minute."}
