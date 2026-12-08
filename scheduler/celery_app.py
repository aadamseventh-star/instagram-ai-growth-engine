"""Celery application: Redis broker, durable-execution settings, one-minute beat tick."""

from __future__ import annotations

from celery import Celery
from kombu.entity import Queue

from backend.core.config import get_settings
from scheduler.registry import DEFAULT_QUEUE, VIDEO_QUEUE

settings = get_settings()

celery_app = Celery("growth_engine", broker=settings.redis_url, include=["scheduler.tasks"])
celery_app.conf.update(
    task_acks_late=True,  # a task is acknowledged only after it finishes ...
    task_reject_on_worker_lost=True,  # ... and is redelivered if the worker dies mid-task
    worker_prefetch_multiplier=1,
    task_ignore_result=True,  # outcomes live in job_runs, not the result backend
    broker_transport_options={"visibility_timeout": 2 * 60 * 60},  # longer than the longest task
    broker_connection_retry_on_startup=True,
    task_default_queue=DEFAULT_QUEUE,
    task_queues=(Queue(DEFAULT_QUEUE), Queue(VIDEO_QUEUE)),
    timezone="UTC",
    enable_utc=True,
    beat_schedule={
        "scheduler-tick": {"task": "scheduler.tick", "schedule": 60.0, "options": {"expires": 55}},
    },
)
