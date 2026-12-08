"""Pure schedule arithmetic: which publishing slots apply on a given local date."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, time
from zoneinfo import ZoneInfo


@dataclass(frozen=True)
class Slot:
    position: int
    local_time: time
    weekday_mask: int  # bit 0 = Monday ... bit 6 = Sunday
    enabled: bool = True


def slots_for_date(local_date: date, tz_name: str, slots: list[Slot], daily_target: int) -> list[datetime]:
    """Timezone-aware datetimes of the slots that apply on ``local_date``, capped at ``daily_target``.

    Slots are taken in time order. Local times that do not exist (DST spring-forward gap) are resolved by
    zoneinfo's fold rules, which is acceptable for publishing schedules.
    """
    tz = ZoneInfo(tz_name)
    weekday_bit = 1 << local_date.weekday()
    applicable = sorted(
        (s for s in slots if s.enabled and s.weekday_mask & weekday_bit),
        key=lambda s: s.local_time,
    )
    return [datetime.combine(local_date, s.local_time, tzinfo=tz) for s in applicable[: max(daily_target, 0)]]


def local_date_of(now_utc: datetime, tz_name: str) -> date:
    if now_utc.tzinfo is None:
        raise ValueError("now_utc must be timezone-aware")
    return now_utc.astimezone(ZoneInfo(tz_name)).date()
