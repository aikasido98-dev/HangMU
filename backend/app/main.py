"""``api`` entrypoint: REST ``/api/v1`` (spec 03 §3.1).

Run with ``uvicorn app.main:create_app --factory``.

The OpenAPI contract is hand-written in ``contracts/openapi/hangmu.v1.yaml`` (spec 03 §3.2), so the
schema FastAPI could generate is not served.
"""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from .core.db import Database
from .core.errors import AppError, CoreError
from .core.http_errors import install_error_handlers
from .core.logging import configure_logging
from .core.request_context import RequestContextMiddleware
from .core.settings import Settings, get_settings


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    configure_logging(settings.log_level)
    database = Database(settings.database_url.get_secret_value()) if settings.database_url else None

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        yield
        if database is not None:
            await database.dispose()

    app = FastAPI(
        title="Hang MU API", docs_url=None, redoc_url=None, openapi_url=None, lifespan=lifespan
    )
    app.state.settings = settings
    app.state.database = database
    install_error_handlers(app)
    app.add_middleware(RequestContextMiddleware)

    @app.get("/healthz", include_in_schema=False)
    async def healthz() -> dict[str, str]:
        """Liveness probe: the process serves requests."""
        return {"status": "ok"}

    @app.get("/readyz", include_in_schema=False)
    async def readyz() -> dict[str, str]:
        """Readiness probe: the database answers."""
        if database is None or not await database.ping():
            raise AppError(CoreError.SERVICE_UNAVAILABLE, "database not ready")
        return {"status": "ready"}

    return app
