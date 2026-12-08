from datetime import UTC, date, datetime, time

import pytest

from scheduler.calendar import Slot, local_date_of, slots_for_date

ALL_DAYS = 0b1111111
SLOTS = [
    Slot(3, time(16, 30), ALL_DAYS),
    Slot(1, time(8, 30), ALL_DAYS),
    Slot(2, time(12, 30), 0b0011111),  # weekdays only
    Slot(4, time(19, 30), ALL_DAYS, enabled=False),
    Slot(5, time(22, 0), ALL_DAYS),
]


def test_slots_sorted_filtered_and_timezone_aware():
    monday = date(2026, 12, 7)
    out = slots_for_date(monday, "Asia/Kolkata", SLOTS, daily_target=5)
    assert [d.strftime("%H:%M") for d in out] == ["08:30", "12:30", "16:30", "22:00"]
    assert out[0].utcoffset().total_seconds() == 5.5 * 3600


def test_weekday_mask_and_target_cap():
    sunday = date(2026, 12, 13)
    times = [d.strftime("%H:%M") for d in slots_for_date(sunday, "Asia/Kolkata", SLOTS, 5)]
    assert times == ["08:30", "16:30", "22:00"]
    assert len(slots_for_date(sunday, "Asia/Kolkata", SLOTS, 2)) == 2
    assert slots_for_date(sunday, "Asia/Kolkata", SLOTS, 0) == []


def test_local_date_crosses_midnight():
    now = datetime(2026, 12, 8, 20, 0, tzinfo=UTC)  # 01:30 next day in India
    assert local_date_of(now, "Asia/Kolkata") == date(2026, 12, 9)
    assert local_date_of(now, "America/New_York") == date(2026, 12, 8)
    with pytest.raises(ValueError):
        local_date_of(datetime(2026, 12, 8), "UTC")
