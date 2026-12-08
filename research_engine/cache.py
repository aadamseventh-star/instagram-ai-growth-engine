"""Response cache in ``research_sources``: identical requests within the TTL reuse the stored response."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from database.models import ResearchSource


def fingerprint(provider: str, tool: str, arguments: dict[str, Any]) -> str:
    canonical = json.dumps({"p": provider, "t": tool, "a": arguments}, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode()).hexdigest()


def get_fresh(db: Session, fp: str, now: datetime) -> ResearchSource | None:
    """The newest successful response for this request that has not expired."""
    return db.scalars(
        select(ResearchSource)
        .where(ResearchSource.request_fingerprint == fp, ResearchSource.expires_at > now,
               ResearchSource.error.is_(None), ResearchSource.response_json.is_not(None))
        .order_by(ResearchSource.fetched_at.desc())
        .limit(1)
    ).first()


def as_json_object(data: Any, text: str) -> dict[str, Any]:
    """JSONB column holds an object; wrap lists and keep non-JSON text verbatim."""
    if isinstance(data, dict):
        return data
    if data is not None:
        return {"items": data}
    return {"text": text}


def store(
    db: Session, *, provider: str, tool: str, arguments: dict[str, Any], fp: str, now: datetime, ttl: timedelta,
    response: dict[str, Any] | None, credits: Decimal | None, error: str | None,
) -> ResearchSource:
    row = ResearchSource(
        provider=provider, tool=tool, request_fingerprint=fp, request_args=arguments, response_json=response,
        fetched_at=now, expires_at=now + ttl, credits_used=credits, error=error,
    )
    db.add(row)
    db.flush()
    return row
