from sqlalchemy import select

from backend.services.control_flags import KILL_SWITCH_KEY, _client
from database.models import AppSettings, AuditLog
from database.session import get_engine, get_sessionmaker
from tests.integration.conftest import OWNER_PASSWORD


def test_defaults_are_safe(auth_client):
    c = auth_client.get("/api/controls").json()
    assert c["selected_mode"] == "development"
    assert c["mode_ceiling"] == "development"
    assert c["effective_mode"] == "development"
    assert c["automation_running"] is False
    assert c["kill_switch_engaged"] is False
    assert c["autonomous_activated_at"] is None


def test_test_mode_is_allowed_but_ceiling_caps_effective_mode(auth_client):
    r = auth_client.post("/api/controls/mode", json={"mode": "test"})
    assert r.status_code == 200
    assert r.json()["selected_mode"] == "test"
    assert r.json()["effective_mode"] == "development"  # ceiling is development


def test_autonomous_blocked_by_ceiling(auth_client):
    r = auth_client.post("/api/controls/mode", json={"mode": "autonomous", "password": OWNER_PASSWORD})
    assert r.status_code == 409
    assert "OPERATING_MODE_CEILING" in r.json()["detail"]


def test_autonomous_requires_password_then_records_activation(auth_client, set_ceiling, db):
    set_ceiling("autonomous")
    r = auth_client.post("/api/controls/mode", json={"mode": "autonomous"})
    assert r.status_code == 409 and "password" in r.json()["detail"]
    r = auth_client.post("/api/controls/mode", json={"mode": "autonomous", "password": "wrong password!!"})
    assert r.status_code == 409
    r = auth_client.post("/api/controls/mode", json={"mode": "autonomous", "password": OWNER_PASSWORD})
    assert r.status_code == 200
    body = r.json()
    assert body["effective_mode"] == "autonomous" and body["autonomous_activated_at"] is not None
    actions = db.scalars(select(AuditLog.action).order_by(AuditLog.created_at)).all()
    assert "mode.set" in actions

    # Leaving autonomous clears the activation.
    r = auth_client.post("/api/controls/mode", json={"mode": "test"})
    assert r.json()["autonomous_activated_at"] is None


def test_kill_switch_stops_everything_and_mirrors_to_redis(auth_client, set_ceiling):
    set_ceiling("autonomous")
    auth_client.post("/api/controls/mode", json={"mode": "autonomous", "password": OWNER_PASSWORD})
    auth_client.post("/api/controls/automation-running", json={"value": True})

    r = auth_client.post("/api/controls/kill-switch", json={"engaged": True})
    assert r.status_code == 200
    c = r.json()
    assert c["kill_switch_engaged"] and c["publishing_paused"] and not c["automation_running"]
    assert c["selected_mode"] == "test" and c["autonomous_activated_at"] is None
    assert c["redis_mirror_updated"] is True
    assert _client().get(KILL_SWITCH_KEY) == b"1"

    # Nothing can restart while engaged.
    assert auth_client.post("/api/controls/automation-running", json={"value": True}).status_code == 409
    assert auth_client.post("/api/controls/publishing-paused", json={"value": False}).status_code == 409
    assert auth_client.post(
        "/api/controls/mode", json={"mode": "autonomous", "password": OWNER_PASSWORD}
    ).status_code == 409

    # Releasing needs the password.
    assert auth_client.post("/api/controls/kill-switch", json={"engaged": False}).status_code == 409
    r = auth_client.post("/api/controls/kill-switch", json={"engaged": False, "password": OWNER_PASSWORD})
    assert r.status_code == 200 and r.json()["kill_switch_engaged"] is False
    assert _client().get(KILL_SWITCH_KEY) == b"0"
    # Release does not silently resume anything.
    assert r.json()["automation_running"] is False and r.json()["publishing_paused"] is True


def test_controls_persist_across_restart(auth_client):
    auth_client.post("/api/controls/kill-switch", json={"engaged": True})
    # Simulate a process restart: drop pooled connections and cached session factories.
    get_engine().dispose()
    get_sessionmaker.cache_clear()
    with get_sessionmaker()() as s:
        assert s.get(AppSettings, 1).kill_switch_engaged is True
    assert auth_client.get("/api/controls").json()["kill_switch_engaged"] is True
