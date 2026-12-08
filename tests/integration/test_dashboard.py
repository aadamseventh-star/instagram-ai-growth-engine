from datetime import timedelta
from decimal import Decimal

from backend.domain.content_state import ContentStatus
from database.base import utcnow
from database.enums import CostCategory, LedgerStatus
from database.models import ContentItem, CostLedgerEntry, InsightSnapshot, PublishedMedia

READ_PATHS = [
    "/api/overview", "/api/research/observations", "/api/topics", "/api/calendar?start=2026-12-01&end=2026-12-31",
    "/api/production", "/api/publishing/queue", "/api/published", "/api/analytics/pillars", "/api/costs",
    "/api/integrations", "/api/logs/jobs", "/api/logs/audit", "/api/production/errors",
]


def test_all_read_endpoints_work_on_empty_database(auth_client):
    for path in READ_PATHS:
        assert auth_client.get(path).status_code == 200, path


def test_empty_overview_reports_unavailable_not_zero(auth_client):
    o = auth_client.get("/api/overview").json()
    assert o["reels_published"] == 0
    assert o["total_views"] == {"value": None, "sample_size": 0, "available": False}
    assert o["total_reach"]["available"] is False
    assert o["follower_growth_30d"] == {"value": None, "available": False}
    c = auth_client.get("/api/costs").json()
    assert c["cost_per_published_reel_usd"] is None
    assert c["cost_per_1000_views_usd"] is None


def test_integrations_never_claim_connected_without_a_check(auth_client):
    items = auth_client.get("/api/integrations").json()["items"]
    assert {i["provider"] for i in items} == {"anthropic", "hasdata", "meta_instagram", "storage"}
    assert all(i["status"] in ("not_configured", "configured") for i in items)


def _published(db, key, pillar, views, reach_available=True):
    c = ContentItem(content_key=key, pillar=pillar, topic=key, status=ContentStatus.PUBLISHED)
    db.add(c)
    db.flush()
    pm = PublishedMedia(content_id=c.id, ig_media_id=f"ig-{key}", published_at=utcnow(), caption_sha256="0" * 64)
    db.add(pm)
    db.flush()
    now = utcnow()
    db.add_all([
        InsightSnapshot(published_media_id=pm.id, captured_at=now - timedelta(hours=23), age_bucket="1h",
                        metric_name="views", value=views / 10, available=True),
        InsightSnapshot(published_media_id=pm.id, captured_at=now, age_bucket="24h", metric_name="views",
                        value=views, available=True),
        InsightSnapshot(published_media_id=pm.id, captured_at=now, age_bucket="24h", metric_name="reach",
                        value=views / 2 if reach_available else None, available=reach_available),
    ])
    return pm


def test_metrics_use_latest_snapshot_and_skip_unavailable(auth_client, db):
    _published(db, "a", "science", 1000)
    _published(db, "b", "science", 3000, reach_available=False)
    _published(db, "c", "economics", 500)
    db.add(CostLedgerEntry(provider="anthropic", category=CostCategory.LLM, amount_usd=Decimal("3.00"),
                           status=LedgerStatus.COMMITTED))
    db.add(CostLedgerEntry(provider="anthropic", category=CostCategory.LLM, amount_usd=Decimal("9.00"),
                           status=LedgerStatus.RESERVED))
    db.commit()

    o = auth_client.get("/api/overview").json()
    assert o["reels_published"] == 3
    assert o["total_views"] == {"value": 4500.0, "sample_size": 3, "available": True}
    assert o["total_reach"] == {"value": 750.0, "sample_size": 2, "available": True}
    assert o["ai_spend_month_usd"] == 3.0  # reservations are not spend
    perf = {p["pillar"]: p for p in o["pillar_performance"]}
    assert perf["science"]["avg_views"] == 2000.0 and perf["science"]["views_sample_size"] == 2

    costs = auth_client.get("/api/costs").json()
    assert costs["cost_per_published_reel_usd"] == 1.0
    assert round(costs["cost_per_1000_views_usd"], 4) == round(3 / 4500 * 1000, 4)

    published = auth_client.get("/api/published").json()["items"]
    b = next(p for p in published if p["ig_media_id"] == "ig-b")
    assert b["metrics"] == {"views": 3000.0}  # unavailable reach omitted, not zero
