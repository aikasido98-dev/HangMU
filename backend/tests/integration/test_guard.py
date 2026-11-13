"""Bearer token, live session and scope checks (spec 03 §3.3, 10 HM-AUTH-013, HM-AUTH-203,
AC-AUTH-04, TC-AUTH-006; DEC-045)."""

import asyncio
import sys
from collections.abc import AsyncIterator
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from typing import Annotated, Any
from uuid import uuid4, uuid7

import httpx2
import pytest
from fastapi import Depends
from sqlalchemy import text

from app.core.clock import FrozenClock
from app.core.crypto import key_material
from app.core.settings import Settings
from app.main import create_app
from app.modules.auth.guard import Caller, Guard, scoped
from app.modules.auth.otp import AuthDeps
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

    @app.get("/test/members-only")
    async def members_only(caller: Annotated[Caller, Depends(scoped("user"))]) -> dict[str, str]:
        return {"user": str(caller.user_id)}

    user = uuid7()
    async with db.transaction() as session:
        await session.execute(
            text("INSERT INTO users (id, status, created_at) VALUES (:i, 'active', :t)"),
            {"i": user, "t": T0},
        )
        login = Login(user, "user", uuid4(), Device("android", "1.0.0"), None)
        issued = await SessionService(deps).create(session, login)
    transport = httpx2.ASGITransport(app=app)
    async with httpx2.AsyncClient(transport=transport, base_url="http://api") as client:
        yield SimpleNamespace(
            client=client,
            clock=clock,
            tokens=tokens,
            user=user,
            sid=issued.session_id,
            sessions=SessionService(deps),
            db=db,
            guard=app.state.guard,
        )
    await db.dispose()


async def call(api: SimpleNamespace, scope: str = "user", token: str | None = None) -> Any:
    bearer = token or api.tokens.issue(api.user, api.sid, scope, "18_plus")[0]
    return await api.client.get("/test/members-only", headers={"Authorization": f"Bearer {bearer}"})


def code(response: Any) -> tuple[int, str]:
    return response.status_code, response.json()["error"]["code"]


@pytest.mark.anyio
async def test_a_live_session_with_the_right_scope_passes(api: SimpleNamespace) -> None:
    response = await call(api)
    assert response.status_code == 200 and response.json() == {"user": str(api.user)}


@pytest.mark.anyio
async def test_ac_auth_04_missing_expired_or_foreign_tokens_are_refused(
    api: SimpleNamespace,
) -> None:
    assert code(await api.client.get("/test/members-only")) == (401, "AUTH_REQUIRED")
    token = api.tokens.issue(api.user, api.sid, "user", "18_plus")[0]
    api.clock.advance(timedelta(minutes=16))
    assert code(await call(api, token=token)) == (401, "AUTH_TOKEN_EXPIRED")
    assert code(await call(api, token="not.a.jwt")) == (401, "AUTH_REQUIRED")


@pytest.mark.anyio
async def test_tc_auth_006_a_pending_token_cannot_reach_member_routes(api: SimpleNamespace) -> None:
    for scope in ("pending", "limited.suspended", "limited.deletion"):
        assert code(await call(api, scope)) == (403, "SCOPE_INSUFFICIENT")


@pytest.mark.anyio
async def test_ac_auth_03_a_revoked_session_stops_working(api: SimpleNamespace) -> None:
    assert (await call(api)).status_code == 200
    async with api.db.transaction() as session:
        await api.sessions.revoke(session, [api.sid], "logout_others")
    await api.guard.forget([api.sid])
    assert code(await call(api)) == (401, "AUTH_SESSION_REVOKED")
