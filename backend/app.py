"""FastAPI application factory."""

from __future__ import annotations

from typing import Any

from fastapi import FastAPI
from sqlalchemy import text

from backend.api.routers import auth, controls, dashboard, research
from backend.core.config import get_settings
from backend.core.logging import configure_logging
from backend.services.control_flags import read_kill_switch
from database.session import get_engine


def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging(settings.log_level, settings.log_json)
    app = FastAPI(
        title="Instagram Growth Engine API",
        version="0.2.0",
        docs_url="/api/docs",
        openapi_url="/api/openapi.json",
        redoc_url=None,
    )
    app.include_router(auth.router)
    app.include_router(controls.router)
    app.include_router(dashboard.router)
    app.include_router(research.router)

    @app.get("/api/health", tags=["system"])
    def health() -> dict[str, Any]:
        """Liveness + dependency checks. Reports failures; does not hide them."""
        db_ok = True
        try:
            with get_engine().connect() as conn:
                conn.execute(text("SELECT 1"))
        except Exception:  # noqa: BLE001 - health check reports any failure
            db_ok = False
        redis_value = read_kill_switch()
        return {"status": "ok" if db_ok else "degraded", "database": db_ok,
                "redis_kill_switch_mirror": redis_value}

    return app


app = create_app()
