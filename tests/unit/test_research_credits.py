from decimal import Decimal

from research_engine.credits import evaluate_credits


def test_refuses_without_limit_or_with_kill_switch():
    assert not evaluate_credits(None, Decimal(0), 10, kill_switch=False).allowed
    assert not evaluate_credits(1000, Decimal(0), 10, kill_switch=True).allowed


def test_limit_counts_existing_usage():
    assert evaluate_credits(100, Decimal(90), 10, kill_switch=False).allowed
    decision = evaluate_credits(100, Decimal(91), 10, kill_switch=False)
    assert not decision.allowed and "limit reached" in (decision.reason or "")
    assert not evaluate_credits(100, Decimal(0), 0, kill_switch=False).allowed
