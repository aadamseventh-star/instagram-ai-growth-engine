"""Operator CLI.

    python -m backend.cli create-owner --email you@example.com      # prompts for the password
    python -m backend.cli reset-password --email you@example.com
    python -m backend.cli kill-switch --engage                        # works even if the dashboard is down
"""

from __future__ import annotations

import argparse
import getpass
import sys
from zoneinfo import ZoneInfo

from sqlalchemy import select

from backend.core.config import get_settings
from backend.core.security import MIN_PASSWORD_LENGTH, hash_password
from backend.services.controls import set_kill_switch
from database.base import utcnow
from database.defaults import ensure_defaults
from database.enums import UserRole
from database.models import User
from database.session import session_scope


def _read_password() -> str:
    password = getpass.getpass(f"Password (min {MIN_PASSWORD_LENGTH} chars): ")
    if password != getpass.getpass("Repeat password: "):
        sys.exit("passwords do not match")
    return password


def create_owner(email: str) -> None:
    password = _read_password()
    with session_scope() as db:
        if db.scalar(select(User).where(User.email == email.lower())):
            sys.exit(f"user {email} already exists")
        db.add(User(email=email.lower(), password_hash=hash_password(password), role=UserRole.OWNER))
    print(f"owner {email} created")


def reset_password(email: str) -> None:
    password = _read_password()
    with session_scope() as db:
        user = db.scalar(select(User).where(User.email == email.lower()))
        if user is None:
            sys.exit(f"no user {email}")
        user.password_hash = hash_password(password)
    print("password updated")


def kill_switch(engage: bool) -> None:
    settings = get_settings()
    with session_scope() as db:
        app = ensure_defaults(db, settings, utcnow().astimezone(ZoneInfo(settings.default_timezone)).date())
        mirrored = set_kill_switch(db, app, settings, engage, user_id=None, actor="system:cli", ip=None,
                                   password_verified=True)
    print(f"kill switch {'ENGAGED' if engage else 'released'}; redis mirror updated: {mirrored}")


def main() -> None:
    parser = argparse.ArgumentParser(prog="backend.cli")
    sub = parser.add_subparsers(dest="cmd", required=True)
    for name in ("create-owner", "reset-password"):
        p = sub.add_parser(name)
        p.add_argument("--email", required=True)
    ks = sub.add_parser("kill-switch")
    group = ks.add_mutually_exclusive_group(required=True)
    group.add_argument("--engage", action="store_true")
    group.add_argument("--release", action="store_true")
    args = parser.parse_args()
    if args.cmd == "create-owner":
        create_owner(args.email)
    elif args.cmd == "reset-password":
        reset_password(args.email)
    else:
        kill_switch(args.engage)


if __name__ == "__main__":
    main()
