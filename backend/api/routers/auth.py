from __future__ import annotations

from datetime import timedelta

from fastapi import APIRouter, HTTPException, Request, Response, status
from pydantic import BaseModel, EmailStr
from sqlalchemy import func, select

from backend.api.deps import CSRF_COOKIE, SESSION_COOKIE, Auth, DbSession, client_ip
from backend.core.config import get_settings
from backend.core.security import new_token, token_digest, verify_password
from backend.services.controls import audit
from database.base import utcnow
from database.models import LoginAttempt, User, UserSession

router = APIRouter(prefix="/api/auth", tags=["auth"])

SESSION_TTL = timedelta(days=7)
LOCKOUT_WINDOW = timedelta(minutes=15)
MAX_FAILURES = 10


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class MeResponse(BaseModel):
    email: str
    role: str
    csrf_token: str


def _set_cookies(response: Response, token: str, csrf: str) -> None:
    secure = get_settings().app_env != "local"
    max_age = int(SESSION_TTL.total_seconds())
    response.set_cookie(SESSION_COOKIE, token, max_age=max_age, httponly=True, secure=secure, samesite="strict",
                        path="/")
    # Readable by the dashboard's JavaScript so it can echo it in the X-CSRF-Token header.
    response.set_cookie(CSRF_COOKIE, csrf, max_age=max_age, httponly=False, secure=secure, samesite="strict",
                        path="/")


@router.post("/login", response_model=MeResponse)
def login(body: LoginRequest, request: Request, response: Response, db: DbSession) -> MeResponse:
    email = body.email.lower()
    ip = client_ip(request)
    since = utcnow() - LOCKOUT_WINDOW
    failures = db.scalar(
        select(func.count()).select_from(LoginAttempt).where(
            LoginAttempt.created_at >= since,
            LoginAttempt.succeeded.is_(False),
            (LoginAttempt.email == email) | (LoginAttempt.ip == ip),
        )
    ) or 0
    if failures >= MAX_FAILURES:
        raise HTTPException(status.HTTP_429_TOO_MANY_REQUESTS, "too many failed attempts; try again later")

    user = db.scalar(select(User).where(User.email == email))
    ok = verify_password(user.password_hash if user else None, body.password) and user is not None and user.is_active
    db.add(LoginAttempt(email=email, ip=ip, succeeded=ok))
    if not ok or user is None:
        db.commit()  # persist the failed attempt even though we raise
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "invalid email or password")

    token, csrf = new_token(), new_token()
    db.add(UserSession(
        user_id=user.id, token_hash=token_digest(token), csrf_token=csrf, expires_at=utcnow() + SESSION_TTL,
        ip=ip, user_agent=(request.headers.get("user-agent") or "")[:512],
    ))
    user.last_login_at = utcnow()
    audit(db, actor=f"user:{user.email}", action="auth.login", before=None, after=None, user_id=user.id, ip=ip)
    _set_cookies(response, token, csrf)
    return MeResponse(email=user.email, role=user.role.value, csrf_token=csrf)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(auth: Auth, response: Response) -> None:
    auth.session.revoked_at = utcnow()
    response.delete_cookie(SESSION_COOKIE, path="/")
    response.delete_cookie(CSRF_COOKIE, path="/")


@router.get("/me", response_model=MeResponse)
def me(auth: Auth) -> MeResponse:
    return MeResponse(email=auth.user.email, role=auth.user.role.value, csrf_token=auth.session.csrf_token)
