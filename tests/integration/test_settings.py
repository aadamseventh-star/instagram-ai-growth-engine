from sqlalchemy import select

from database.models import AuditLog


def test_default_settings(auth_client):
    s = auth_client.get("/api/settings").json()
    assert s["timezone"] == "Asia/Kolkata"
    assert s["daily_reel_target"] == 5
    assert [p["key"] for p in s["pillars"]] == ["science", "ai_tech", "economics", "engineering_history", "psychology"]
    assert all(p["enabled"] for p in s["pillars"])
    assert [x["local_time"] for x in s["slots"]] == ["08:30:00", "12:30:00", "16:30:00", "19:30:00", "22:00:00"]


def test_update_settings_validates_and_audits(auth_client, db):
    assert auth_client.put("/api/settings", json={"timezone": "Not/AZone"}).status_code == 422
    assert auth_client.put("/api/settings", json={"daily_reel_target": 999}).status_code == 422
    assert auth_client.put("/api/settings", json={"enabled_pillars": ["cooking"]}).status_code == 422

    r = auth_client.put("/api/settings", json={"timezone": "Europe/London", "daily_reel_target": 3,
                                               "enabled_pillars": ["science", "psychology"]})
    assert r.status_code == 200
    s = r.json()
    assert s["timezone"] == "Europe/London" and s["daily_reel_target"] == 3
    assert [p["key"] for p in s["pillars"] if p["enabled"]] == ["science", "psychology"]
    assert db.scalar(select(AuditLog).where(AuditLog.action == "settings.update")) is not None


def test_replace_slots(auth_client):
    slots = [{"position": 1, "local_time": "09:00", "weekday_mask": 31, "enabled": True},
             {"position": 2, "local_time": "18:00"}]
    r = auth_client.put("/api/settings/slots", json=slots)
    assert r.status_code == 200
    assert [(s["local_time"], s["weekday_mask"]) for s in r.json()["slots"]] == [("09:00:00", 31), ("18:00:00", 127)]
    dup = [{"position": 1, "local_time": "09:00"}, {"position": 2, "local_time": "09:00"}]
    assert auth_client.put("/api/settings/slots", json=dup).status_code == 422


def test_budget_defaults_to_none_and_can_be_set(auth_client):
    b = auth_client.get("/api/budgets/current").json()
    assert b["monthly_limit_usd"] is None and b["per_video_limit_usd"] is None
    r = auth_client.put("/api/budgets/current", json={"monthly_limit_usd": "150", "per_video_limit_usd": "4.5",
                                                      "research_credit_limit": 5000})
    assert r.status_code == 200
    assert float(r.json()["monthly_limit_usd"]) == 150.0
    assert auth_client.put("/api/budgets/current", json={"monthly_limit_usd": "-1"}).status_code == 422
