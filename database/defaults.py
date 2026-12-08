"""Idempotent creation of the rows the application needs to run.

Called at API and worker start-up. Never overwrites values the owner has changed in the dashboard.
"""

from __future__ import annotations

from datetime import date, time

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.core.config import Settings
from database.models import AppSettings, Budget, PublishingSlot

# Placeholder slot times (Asia/Kolkata by default). They are a starting point to be tuned with real
# analytics, not a claim about optimal posting times.
DEFAULT_SLOT_TIMES: tuple[time, ...] = (time(8, 30), time(12, 30), time(16, 30), time(19, 30), time(22, 0))


def month_start(d: date) -> date:
    return d.replace(day=1)


def ensure_defaults(session: Session, settings: Settings, today: date) -> AppSettings:
    app = session.get(AppSettings, 1)
    if app is None:
        app = AppSettings(
            id=1,
            timezone=settings.default_timezone,
            daily_reel_target=settings.default_daily_reel_target,
        )
        session.add(app)

    if session.scalar(select(PublishingSlot.id).limit(1)) is None:
        for position, local_time in enumerate(DEFAULT_SLOT_TIMES, start=1):
            session.add(PublishingSlot(position=position, local_time=local_time))

    current_month = month_start(today)
    if session.scalar(select(Budget.id).where(Budget.period_month == current_month)) is None:
        previous = session.scalar(select(Budget).order_by(Budget.period_month.desc()).limit(1))
        session.add(
            Budget(
                period_month=current_month,
                # Carry the owner's last limits forward; otherwise start from the environment (None = refuse).
                monthly_limit_usd=previous.monthly_limit_usd if previous else settings.monthly_budget_usd,
                per_video_limit_usd=previous.per_video_limit_usd if previous else settings.per_video_budget_usd,
                research_credit_limit=(
                    previous.research_credit_limit if previous else settings.research_monthly_credit_limit
                ),
            )
        )
    session.flush()
    return app
