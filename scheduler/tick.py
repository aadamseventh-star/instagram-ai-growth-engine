"""The one-minute scheduler tick.

Reads runtime settings from Postgres on every run, so dashboard changes (timezone, slots, pause, kill
switch) take effect within a minute without restarting anything.
"""

from __future__ import annotations

import uuid
from collections.abc import Callable
from datetime import datetime
from typing import Any
from zoneinfo import ZoneInfo

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.core.config import Settings
from database.defaults import ensure_defaults
from database.enums import JobStatus
from database.models import JobRun, PublishingSlot
from scheduler.calendar import Slot, local_date_of, slots_for_date
from scheduler.jobs import enqueue_once, kill_switch_engaged, reclaim_expired
from scheduler.registry import get_spec

Dispatch = Callable[[str, uuid.UUID], str]  # (queue, job_id) -> celery task id
DISPATCH_BATCH = 50
RESEARCH_JOB = "research.run"  # handler in research_engine.jobs


def run_tick(db: Session, settings: Settings, now: datetime, dispatch: Dispatch) -> dict[str, Any]:
    app = ensure_defaults(db, settings, local_date_of(now, settings.default_timezone))
    app.scheduler_heartbeat_at = now

    requeued = reclaim_expired(db, now)
    killed = kill_switch_engaged(db)

    dispatched: list[str] = []
    failed_unknown: list[str] = []
    held_by_kill_switch = 0
    queued = db.scalars(
        select(JobRun)
        .where(JobRun.status == JobStatus.QUEUED, JobRun.celery_task_id.is_(None))
        .order_by(JobRun.created_at)
        .limit(DISPATCH_BATCH)
        .with_for_update(skip_locked=True)
    ).all()
    for job in queued:
        spec = get_spec(job.job_type)
        if spec is None:
            job.status = JobStatus.FAILED
            job.error = f"no handler registered for job type '{job.job_type}'"
            job.finished_at = now
            failed_unknown.append(job.idempotency_key)
            continue
        if spec.external and killed:
            held_by_kill_switch += 1
            continue
        job.celery_task_id = dispatch(spec.queue, job.id)
        dispatched.append(job.idempotency_key)

    local_date = local_date_of(now, app.timezone)
    research_enqueued = False
    local_time = now.astimezone(ZoneInfo(app.timezone)).time()
    if app.automation_running and not killed and local_time >= settings.research_local_time:
        # One scheduled research run per local day; the idempotency key makes repeated ticks no-ops.
        research_enqueued = enqueue_once(db, RESEARCH_JOB, f"{RESEARCH_JOB}:{local_date.isoformat()}",
                                         {"trigger": "schedule"}) is not None

    slots = [Slot(s.position, s.local_time, s.weekday_mask, s.enabled)
             for s in db.scalars(select(PublishingSlot))]
    todays_slots = slots_for_date(local_date, app.timezone, slots, app.daily_reel_target)

    return {
        "at": now.isoformat(),
        "kill_switch": killed,
        "automation_running": app.automation_running,
        "local_date": local_date.isoformat(),
        "todays_slots": [s.isoformat() for s in todays_slots],
        "requeued": len(requeued),
        "dispatched": dispatched,
        "failed_unknown_type": failed_unknown,
        "held_by_kill_switch": held_by_kill_switch,
        "research_enqueued": research_enqueued,
    }
