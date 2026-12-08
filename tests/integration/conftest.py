"""Integration fixtures: a real PostgreSQL database (TEST_DATABASE_URL) and Redis (TEST_REDIS_URL).

Tests are skipped when TEST_DATABASE_URL is unset; CI provides both services.
"""

from __future__ import annotations

import os
from collections.abc import Iterator

import pytest

TEST_DB = os.environ.get("TEST_DATABASE_URL")
TEST_REDIS = os.environ.get("TEST_REDIS_URL", "redis://localhost:6379/15")

if not TEST_DB:
    pytest.skip("TEST_DATABASE_URL not set; skipping integration tests", allow_module_level=True)

os.environ["DATABASE_URL"] = TEST_DB
os.environ["REDIS_URL"] = TEST_REDIS

from alembic import command  # noqa: E402
from alembic.config import Config  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import text  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402

from backend.core import config as config_module  # noqa: E402
from backend.core.security import hash_password  # noqa: E402
from backend.services import control_flags  # noqa: E402
from database.base import Base  # noqa: E402
from database.enums import UserRole  # noqa: E402
from database.models import User  # noqa: E402
from database.session import get_engine, get_sessionmaker  # noqa: E402

OWNER_EMAIL = "owner@example.com"
OWNER_PASSWORD = "correct horse battery staple"


def _clear_caches() -> None:
    config_module.get_settings.cache_clear()
    get_engine.cache_clear()
    get_sessionmaker.cache_clear()
    control_flags._client.cache_clear()


@pytest.fixture(scope="session", autouse=True)
def migrated_db() -> Iterator[None]:
    _clear_caches()
    cfg = Config("alembic.ini")
    cfg.cmd_opts = type("o", (), {"x": [f"url={TEST_DB}"]})()  # type: ignore[assignment]
    command.downgrade(cfg, "base")
    command.upgrade(cfg, "head")
    yield


@pytest.fixture(autouse=True)
def clean_db(migrated_db: None) -> Iterator[None]:
    tables = ", ".join(f'"{t.name}"' for t in Base.metadata.sorted_tables)
    with get_engine().begin() as conn:
        conn.execute(text(f"TRUNCATE {tables} RESTART IDENTITY CASCADE"))
    control_flags._client().flushdb()
    yield


@pytest.fixture
def db() -> Iterator[Session]:
    session = get_sessionmaker()()
    try:
        yield session
        session.commit()
    finally:
        session.close()


@pytest.fixture
def owner(db: Session) -> User:
    user = User(email=OWNER_EMAIL, password_hash=hash_password(OWNER_PASSWORD), role=UserRole.OWNER)
    db.add(user)
    db.commit()
    return user


@pytest.fixture
def client() -> Iterator[TestClient]:
    from backend.app import create_app

    with TestClient(create_app(), base_url="http://testserver") as c:
        yield c


@pytest.fixture
def auth_client(client: TestClient, owner: User) -> TestClient:
    r = client.post("/api/auth/login", json={"email": OWNER_EMAIL, "password": OWNER_PASSWORD})
    assert r.status_code == 200, r.text
    client.headers["X-CSRF-Token"] = r.json()["csrf_token"]
    return client


@pytest.fixture
def set_ceiling(monkeypatch: pytest.MonkeyPatch):  # type: ignore[no-untyped-def]
    def _set(value: str) -> None:
        monkeypatch.setenv("OPERATING_MODE_CEILING", value)
        config_module.get_settings.cache_clear()

    yield _set
    config_module.get_settings.cache_clear()
