from tests.integration.conftest import OWNER_EMAIL, OWNER_PASSWORD


def test_login_sets_httponly_session_and_csrf_cookie(client, owner):
    r = client.post("/api/auth/login", json={"email": OWNER_EMAIL, "password": OWNER_PASSWORD})
    assert r.status_code == 200
    cookies = r.headers.get_list("set-cookie")
    session_cookie = next(c for c in cookies if c.startswith("ige_session="))
    assert "HttpOnly" in session_cookie and "SameSite=strict" in session_cookie
    assert any(c.startswith("ige_csrf=") and "HttpOnly" not in c for c in cookies)
    assert client.get("/api/auth/me").json()["email"] == OWNER_EMAIL


def test_wrong_password_and_unknown_user_look_identical(client, owner):
    a = client.post("/api/auth/login", json={"email": OWNER_EMAIL, "password": "wrong password!!"})
    b = client.post("/api/auth/login", json={"email": "nobody@example.com", "password": "wrong password!!"})
    assert a.status_code == b.status_code == 401
    assert a.json() == b.json()


def test_lockout_after_repeated_failures(client, owner):
    for _ in range(10):
        client.post("/api/auth/login", json={"email": OWNER_EMAIL, "password": "nope nope nope"})
    r = client.post("/api/auth/login", json={"email": OWNER_EMAIL, "password": OWNER_PASSWORD})
    assert r.status_code == 429


def test_endpoints_require_auth(client):
    for path in ("/api/overview", "/api/controls", "/api/settings", "/api/logs/audit"):
        assert client.get(path).status_code == 401


def test_mutations_require_csrf(auth_client):
    token = auth_client.headers.pop("X-CSRF-Token")
    assert auth_client.post("/api/controls/publishing-paused", json={"value": True}).status_code == 403
    auth_client.headers["X-CSRF-Token"] = "forged"
    assert auth_client.post("/api/controls/publishing-paused", json={"value": True}).status_code == 403
    auth_client.headers["X-CSRF-Token"] = token
    assert auth_client.post("/api/controls/publishing-paused", json={"value": True}).status_code == 200


def test_logout_revokes_session(auth_client):
    assert auth_client.post("/api/auth/logout").status_code == 204
    assert auth_client.get("/api/auth/me").status_code == 401
