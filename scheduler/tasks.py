"""Celery task entry points. Business logic lives in scheduler.tick / scheduler.jobs."""

from __future__ import annotations

import uuid
from typing import Any

import redis

import scheduler.handlers  # noqa: F401 - registers job types
from backend.core.config import get_settings
from backend.core.logging import configure_logging, get_logger
from database.base import utcnow
from database.session import get_sessionmaker
from scheduler.celery_app import celery_app
from scheduler.jobs import run_job
from scheduler.registry import get_spec
from scheduler.tick import run_tick

settings = get_settings()
configure_logging(settings.log_level, settings.log_json)
log = get_logger(__name__)

TICK_LOCK_KEY = "ige:lock:tick"


def _dispatch(queue: str, job_id: uuid.UUID) -> str:
    result = execute_job.apply_async(args=[str(job_id)], queue=queue)
    return str(result.id)


@celery_app.task(name="scheduler.tick")
def tick() -> dict[str, Any] | None:
    lock = redis.Redis.from_url(settings.redis_url).lock(TICK_LOCK_KEY, timeout=55, blocking=False)
    if not lock.acquire():
        log.warning("tick_skipped_overlap")
        return None
    try:
        with get_sessionmaker()() as db:
            summary = run_tick(db, settings, utcnow(), _dispatch)
            db.commit()
        log.info("tick", **summary)
        return summary
    finally:
        lock.release()


@celery_app.task(name="scheduler.execute_job")
def execute_job(job_id: str) -> str:
    with get_sessionmaker()() as db:
        from database.models import JobRun

        job = db.get(JobRun, uuid.UUID(job_id))
        if job is None:
            log.error("job_missing", job_id=job_id)
            return "missing"
        spec = get_spec(job.job_type)
        if spec is None:
            return "unregistered"
        status = run_job(db, job.id, spec.handler, external=spec.external)
        log.info("job_finished", job_id=job_id, job_type=job.job_type, status=status.value)
        return status.value
