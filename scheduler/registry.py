"""Registry of job types the scheduler may dispatch.

Stages 3–8 register their handlers here (research collection, planning, production, publishing,
insights, reports). A queued job whose type has no registered handler is marked failed rather than
silently ignored.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from sqlalchemy.orm import Session

from database.models import JobRun

Handler = Callable[[Session, JobRun], dict[str, Any] | None]

DEFAULT_QUEUE = "default"
VIDEO_QUEUE = "video"


@dataclass(frozen=True)
class JobSpec:
    job_type: str
    handler: Handler
    external: bool  # calls third-party services or spends money -> blocked by the kill switch
    queue: str = DEFAULT_QUEUE


_REGISTRY: dict[str, JobSpec] = {}


def register(spec: JobSpec) -> JobSpec:
    if spec.job_type in _REGISTRY:
        raise ValueError(f"job type already registered: {spec.job_type}")
    _REGISTRY[spec.job_type] = spec
    return spec


def get_spec(job_type: str) -> JobSpec | None:
    return _REGISTRY.get(job_type)


def registered_types() -> list[str]:
    return sorted(_REGISTRY)
