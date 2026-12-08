"""Fast-path mirror of the kill switch in Redis.

Postgres (``app_settings.kill_switch_engaged``) is authoritative. Redis lets workers check the switch
before every external write or paid call without a database round trip. If Redis is unreachable, callers
fall back to the database value, and a failure to *engage* in Redis is logged loudly but never blocks the
database write.
"""

from __future__ import annotations

from functools import lru_cache

import redis

from backend.core.config import get_settings
from backend.core.logging import get_logger

KILL_SWITCH_KEY = "ige:kill_switch"
log = get_logger(__name__)


@lru_cache(maxsize=1)
def _client() -> redis.Redis:
    return redis.Redis.from_url(get_settings().redis_url, socket_timeout=2, socket_connect_timeout=2)


def mirror_kill_switch(engaged: bool) -> bool:
    """Write the switch to Redis. Returns False (and logs) if Redis is unavailable."""
    try:
        _client().set(KILL_SWITCH_KEY, "1" if engaged else "0")
        return True
    except redis.RedisError as exc:
        log.error("kill_switch_mirror_failed", engaged=engaged, error=str(exc))
        return False


def read_kill_switch() -> bool | None:
    """Return the mirrored value, or None if Redis is unavailable or the key is unset."""
    try:
        value = _client().get(KILL_SWITCH_KEY)
    except redis.RedisError:
        return None
    if value is None:
        return None
    return bool(value == b"1")
