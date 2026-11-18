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
        logins = [Login(user, "user", uuid4(), Device("android", "1.0.0"), None) for _ in range(3)]
        others = [await app.state.sessions.create(session, login) for login in logins[1:]]
        issued = await app.state.sessions.create(session, logins[0])
        stranger = uuid7()
        await session.execute(
            text("INSERT INTO users (id, status, created_at) VALUES (:i, 'active', :t)"),
            {"i": stranger, "t": T0},
        )
        login = Login(stranger, "user", uuid4(), Device("ios", "1.0.0"), None)
        theirs = await app.state.sessions.create(session, login)
    access = tokens.issue(user, issued.session_id, "user", "18_plus")[0]
    other_access = tokens.issue(user, others[0].session_id, "user", "18_plus")[0]
    transport = httpx2.ASGITransport(app=app)
    async with httpx2.AsyncClient(transport=transport, base_url="http://api") as client:
        yield SimpleNamespace(
            client=client,
            clock=clock,
            refresh=issued.refresh_token,
            access=access,
            other_access=other_access,
            sid=issued.session_id,
            other_sid=others[0].session_id,
            stranger_sid=theirs.session_id,
            db=db,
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


def bearer(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.anyio
async def test_ac_auth_03_end_the_other_sessions_then_all(api: SimpleNamespace) -> None:
    listed = (await api.client.get("/api/v1/me/sessions", headers=bearer(api.access))).json()
    assert len(listed["data"]) == 3
    assert [s["current"] for s in listed["data"]].count(True) == 1
    ended = await api.client.delete(
        "/api/v1/me/sessions", params={"scope": "others"}, headers=bearer(api.access)
    )
    assert ended.status_code == 204
    other = await api.client.get("/api/v1/me/sessions", headers=bearer(api.other_access))
    assert other.json()["error"]["code"] == "AUTH_SESSION_REVOKED"
    mine = await api.client.get("/api/v1/me/sessions", headers=bearer(api.access))
    assert [s["id"] for s in mine.json()["data"]] == [str(api.sid)]
    await api.client.delete(
        "/api/v1/me/sessions", params={"scope": "all"}, headers=bearer(api.access)
    )
    gone = await api.client.get("/api/v1/me/sessions", headers=bearer(api.access))
    assert gone.json()["error"]["code"] == "AUTH_SESSION_REVOKED"


@pytest.mark.anyio
async def test_a_session_of_someone_else_looks_like_no_session(api: SimpleNamespace) -> None:
    missing = await api.client.delete(f"/api/v1/me/sessions/{uuid4()}", headers=bearer(api.access))
    assert (missing.status_code, missing.json()["error"]["code"]) == (404, "NOT_FOUND")
    one = await api.client.delete(
        f"/api/v1/me/sessions/{api.other_sid}", headers=bearer(api.access)
    )
    assert one.status_code == 204


@pytest.mark.anyio
async def test_ac_auth_05_a_token_reaches_its_own_account_only(api: SimpleNamespace) -> None:
    url = f"/api/v1/me/sessions/{api.stranger_sid}"
    refused = await api.client.delete(url, headers=bearer(api.access))
    assert (refused.status_code, refused.json()["error"]["code"]) == (404, "NOT_FOUND")
    listed = await api.client.get("/api/v1/me/sessions", headers=bearer(api.access))
    assert str(api.stranger_sid) not in {s["id"] for s in listed.json()["data"]}
    async with api.db.transaction() as session:
        query = text("SELECT revoked_at FROM sessions WHERE id = :i")
        assert (await session.execute(query, {"i": api.stranger_sid})).scalar_one() is None
