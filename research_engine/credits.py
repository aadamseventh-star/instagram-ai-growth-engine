"""Research credit budget, recorded in ``cost_ledger`` (category ``research``, unit ``credits``).

Every live call first *reserves* its estimated credits. The reservation is committed when HasData returns
a response and released when the call fails before returning data (HasData states that only successful
requests are charged). Reserved and committed credits both count against the monthly limit, so concurrent
runs cannot overspend; the budget row is locked while checking.

HasData does not report the credits a call used through MCP, so the committed amount is the configured
estimate (``HASDATA_CREDITS_PER_CALL``). Compare with HasData's own usage page.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, time
from decimal import Decimal
from zoneinfo import ZoneInfo

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from database.defaults import month_start
from database.enums import CostCategory, LedgerStatus
from database.models import Budget, CostLedgerEntry

UNIT = "credits"


class CreditLimitError(RuntimeError):
    """The reservation was refused; no call may be made."""

    retryable = False


@dataclass(frozen=True)
class CreditDecision:
    allowed: bool
    reason: str | None = None


def evaluate_credits(limit: int | None, used: Decimal, requested: int, *, kill_switch: bool) -> CreditDecision:
    if kill_switch:
        return CreditDecision(False, "kill switch engaged")
    if limit is None:
        return CreditDecision(False, "no monthly research credit limit is set (Settings → Budgets)")
    if requested <= 0:
        return CreditDecision(False, "requested credits must be positive")
    if used + requested > limit:
        return CreditDecision(False, f"monthly research credit limit reached ({used} used + {requested} > {limit})")
    return CreditDecision(True)


def month_bounds(today_local: date, tz: str) -> tuple[date, datetime]:
    start = month_start(today_local)
    return start, datetime.combine(start, time(0), tzinfo=ZoneInfo(tz))


def credits_used(db: Session, since: datetime, provider: str | None = None) -> Decimal:
    q = select(func.coalesce(func.sum(CostLedgerEntry.units), 0)).where(
        CostLedgerEntry.category == CostCategory.RESEARCH,
        CostLedgerEntry.status.in_([LedgerStatus.RESERVED, LedgerStatus.COMMITTED]),
        CostLedgerEntry.created_at >= since,
    )
    if provider:
        q = q.where(CostLedgerEntry.provider == provider)
    return Decimal(db.scalar(q) or 0)


def reserve(
    db: Session, *, provider: str, credits: int, now: datetime, tz: str, kill_switch: bool, ref: str
) -> CostLedgerEntry:
    period, since = month_bounds(now.astimezone(ZoneInfo(tz)).date(), tz)
    budget = db.scalar(select(Budget).where(Budget.period_month == period).with_for_update())
    limit = budget.research_credit_limit if budget is not None else None
    decision = evaluate_credits(limit, credits_used(db, since), credits, kill_switch=kill_switch)
    if not decision.allowed:
        raise CreditLimitError(decision.reason or "refused")
    entry = CostLedgerEntry(
        provider=provider, category=CostCategory.RESEARCH, units=Decimal(credits), unit=UNIT,
        amount_usd=Decimal(0), status=LedgerStatus.RESERVED, external_ref=ref[:256],
    )
    db.add(entry)
    db.flush()
    return entry


def commit(entry: CostLedgerEntry, usd_per_credit: Decimal | None) -> None:
    entry.status = LedgerStatus.COMMITTED
    entry.succeeded = True
    if usd_per_credit is not None and entry.units is not None:
        entry.amount_usd = (entry.units * usd_per_credit).quantize(Decimal("0.0001"))


def release(entry: CostLedgerEntry) -> None:
    entry.status = LedgerStatus.RELEASED
    entry.succeeded = False
    entry.amount_usd = Decimal(0)
