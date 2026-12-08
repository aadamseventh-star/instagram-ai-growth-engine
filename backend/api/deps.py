"""Request dependencies: database session, authenticated user, CSRF enforcement."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.core.security import constant_time_equals, token_digest
from database.base import utcnow
from database.enums import UserRole
from database.models import User, UserSession
from database.session import get_sessionmaker

SESSION_COOKIE = "ige_session"
CSRF_COOKIE = "ige_csrf"
CSRF_HEADER = "X-CSRF-Token"
SAFE_METHODS = frozenset({"GET", "HEAD", "OPTIONS"})


def get_db() -> Iterator[Session]:
    session = get_sessionmaker()()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


DbSession = Annotated[Session, Depends(get_db)]


@dataclass(frozen=True)
class AuthContext:
    user: User
    session: UserSession

    @property
    def actor(self) -> str:
        return f"user:{self.user.email}"


def client_ip(request: Request) -> str | None:
    # Behind Caddy the client address is in X-Forwarded-For; Caddy overwrites it, so the first hop is trusted.
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()[:64]
    return request.client.host if request.client else None


def get_auth(request: Request, db: DbSession) -> AuthContext:
    token = request.cookies.get(SESSION_COOKIE)
    if not token:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "not authenticated")
    user_session = db.scalar(select(UserSession).where(UserSession.token_hash == token_digest(token)))
    now = utcnow()
    if (
        user_session is None
        or user_session.revoked_at is not None
        or user_session.expires_at <= now
        or not user_session.user.is_active
    ):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "session expired")

    if request.method not in SAFE_METHODS:
        header = request.headers.get(CSRF_HEADER, "")
        if not header or not constant_time_equals(header, user_session.csrf_token):
            raise HTTPException(status.HTTP_403_FORBIDDEN, "CSRF token missing or invalid")
    return AuthContext(user=user_session.user, session=user_session)


Auth = Annotated[AuthContext, Depends(get_auth)]


def require_owner(auth: Auth) -> AuthContext:
    if auth.user.role is not UserRole.OWNER:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "owner role required")
    return auth


Owner = Annotated[AuthContext, Depends(require_owner)]
