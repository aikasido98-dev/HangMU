"""POST /auth/refresh and /auth/logout over HTTP (spec 10 §10.6, AC-AUTH-03, AC-AUTH-12)."""

import asyncio
import sys
from collections.abc import AsyncIterator
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from typing import Any
from uuid import uuid4, uuid7

import httpx2
import pytest
from sqlalchemy import text

from app.core.clock import FrozenClock
from app.core.crypto import key_material
from app.core.settings import Settings
from app.main import create_app
from app.modules.auth.guard import Guard
from app.modules.auth.otp import AuthDeps
from app.modules.auth.refresh import RefreshService
from app.modules.auth.sessions import Device, Login, SessionService
from app.modules.auth.tokens import TokenSigner, signing_keys

from .conftest import alembic

T0 = datetime(2026, 11, 13, 9, 0, tzinfo=UTC)


@pytest.fixture
def anyio_backend() -> tuple[str, dict[str, Any]]:
    loop = {"loop_factory": asyncio.SelectorEventLoop} if sys.platform == "win32" else {}
    return ("asyncio", loop)


@pytest.fixture
async def api(fresh_database: str) -> AsyncIterator[SimpleNamespace]:
    alembic(fresh_database, "upgrade", "head")
    app = create_app(Settings(app_env="ci", database_url=fresh_database))
    await app.state.config.start()
    clock, db = FrozenClock(T0), app.state.database
    deps = AuthDeps(db, key_material(Settings(app_env="ci")), app.state.config, clock)
    tokens = TokenSigner(signing_keys(Settings(app_env="ci")), clock, timedelta(minutes=15))
    app.state.guard = Guard(deps, tokens, None)
    app.state.sessions = SessionService(deps)
    app.state.refresh = RefreshService(deps, tokens, app.state.guard)
    user = uuid7()
    async with db.transaction() as session:
        await session.execute(
            text("INSERT INTO users (id, status, created_at) VALUES (:i, 'active', :t)"),
            {"i": user, "t": T0},
        )
        login = Login(user, "user", uuid4(), Device("android", "1.0.0"), None)
        issued = await app.state.sessions.create(session, login)
    access = tokens.issue(user, issued.session_id, "user", "18_plus")[0]
    transport = httpx2.ASGITransport(app=app)
    async with httpx2.AsyncClient(transport=transport, base_url="http://api") as client:
        yield SimpleNamespace(
            client=client, clock=clock, refresh=issued.refresh_token, access=access
        )
    await db.dispose()


@pytest.mark.anyio
async def test_ac_auth_12_refresh_twice_in_the_window_then_reuse(api: SimpleNamespace) -> None:
    body = {"refresh_token": api.refresh}
    first = await api.client.post("/api/v1/auth/refresh", json=body)
    second = await api.client.post("/api/v1/auth/refresh", json=body)
    assert first.status_code == 200 and first.headers["Cache-Control"] == "no-store"
    assert first.json() == second.json()
    api.clock.advance(timedelta(seconds=11))
    reused = await api.client.post("/api/v1/auth/refresh", json=body)
    assert (reused.status_code, reused.json()["error"]["code"]) == (401, "AUTH_REFRESH_REUSED")


@pytest.mark.anyio
async def test_logout_ends_the_session_for_every_token_of_it(api: SimpleNamespace) -> None:
    headers = {"Authorization": f"Bearer {api.access}"}
    assert (await api.client.post("/api/v1/auth/logout", headers=headers)).status_code == 204
    again = await api.client.post("/api/v1/auth/logout", headers=headers)
    assert (again.status_code, again.json()["error"]["code"]) == (401, "AUTH_SESSION_REVOKED")
    stale = await api.client.post("/api/v1/auth/refresh", json={"refresh_token": api.refresh})
    assert stale.json()["error"]["code"] == "AUTH_SESSION_REVOKED"
