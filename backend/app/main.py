"""``api`` entrypoint: REST ``/api/v1`` (spec 03 §3.1).

Run with ``uvicorn app.main:create_app --factory``.

The OpenAPI contract is hand-written in ``contracts/openapi/hangmu.v1.yaml`` (spec 03 §3.2), so the
schema FastAPI could generate is not served.
"""

from __future__ import annotations

import asyncio
import contextlib
import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import timedelta

from fastapi import FastAPI, Request

from .core.clock import SystemClock
from .core.config import ConfigService, DbConfigSource, MemoryConfigSource, Registry
from .core.config.api import router as config_router
from .core.db import Database
from .core.errors import AppError, CoreError
from .core.http_errors import install_error_handlers
from .core.idempotency import IdempotencyStore
from .core.logging import configure_logging
from .core.pagination import CursorCodec, parse_signing_keys
from .core.request_context import RequestContextMiddleware
from .core.settings import Settings, get_settings


def _cursor_keys(settings: Settings) -> dict[str, bytes]:
    if settings.cursor_keys is not None:
        return parse_signing_keys(settings.cursor_keys.get_secret_value())
    if settings.app_env in ("local", "ci"):
        return {"ephemeral": os.urandom(32)}  # cursors die with the process; fine for tests
    raise RuntimeError("CURSOR_KEYS is required outside local and ci")


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    configure_logging(settings.log_level)
    registry = Registry.load(settings.config_dir, settings.app_env)
    database = Database(settings.database_url.get_secret_value()) if settings.database_url else None
    source = DbConfigSource(database) if database is not None else MemoryConfigSource()
    config = ConfigService(registry, source, SystemClock())

    async def refresh_forever() -> None:
        while True:
            await asyncio.sleep(config.refresh_interval.total_seconds())
            await config.refresh()

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        await config.start()
        refresher = asyncio.create_task(refresh_forever())
        yield
        refresher.cancel()
        with contextlib.suppress(asyncio.CancelledError):
            await refresher
        if database is not None:
            await database.dispose()

    app = FastAPI(
        title="Hang MU API", docs_url=None, redoc_url=None, openapi_url=None, lifespan=lifespan
    )
    app.state.settings = settings
    app.state.registry = registry
    app.state.config = config
    app.state.cursors = CursorCodec(
        _cursor_keys(settings),
        SystemClock(),
        timedelta(hours=registry.value("api.cursor.ttl_hours")),
    )
    app.state.database = database
    if database is not None:
        app.state.idempotency = IdempotencyStore(
            database,
            SystemClock(),
            ttl=timedelta(hours=registry.value("api.idempotency.ttl_hours")),
            in_progress_timeout=timedelta(
                seconds=registry.value("api.idempotency.in_progress_timeout_seconds")
            ),
        )
    install_error_handlers(app)
    app.include_router(config_router)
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


def idempotency_store(request: Request) -> IdempotencyStore:
    """Dependency for command handlers (spec 03 §3.2.2)."""
    store: IdempotencyStore = request.app.state.idempotency
    return store
