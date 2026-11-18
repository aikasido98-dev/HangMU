"""POST /auth/owner-confirmation (spec 10 §10.3 mục 8, HM-AUTH-016, AC-AUTH-13; ASM-399, 400)."""

import asyncio
import sys
from collections.abc import AsyncIterator
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from typing import Any
from uuid import uuid4, uuid7

import httpx2
import jwt
import pytest
from sqlalchemy import text

from app.core.clock import FrozenClock
from app.core.crypto import key_material
from app.core.settings import Settings
from app.main import create_app
from app.modules.auth.guard import Guard
from app.modules.auth.otp import AuthDeps
from app.modules.auth.owner import OwnerConfirmation
from app.modules.auth.refresh import RefreshService
from app.modules.auth.sessions import Device, Login, SessionService
from app.modules.auth.tokens import OWNER_CHECK, TokenSigner, signing_keys

from .conftest import alembic

T0 = datetime(2026, 11, 18, 9, 0, tzinfo=UTC)
PHONE = "+84901234567"
URL = "/api/v1/auth/owner-confirmation"


@pytest.fixture
def anyio_backend() -> tuple[str, dict[str, Any]]:
    loop = {"loop_factory": asyncio.SelectorEventLoop} if sys.platform == "win32" else {}
    return ("asyncio", loop)


@pytest.fixture
async def api(fresh_database: str) -> AsyncIterator[SimpleNamespace]:
    """An account idle for 200 days, one old session of its owner, and a new device that just
    passed OTP on the recycled number (what verify leaves behind for AUTH-13)."""
    alembic(fresh_database, "upgrade", "head")
    app = create_app(Settings(app_env="ci", database_url=fresh_database))
    await app.state.config.start()
    clock, db = FrozenClock(T0), app.state.database
    deps = AuthDeps(db, key_material(Settings(app_env="ci")), app.state.config, clock)
    tokens = TokenSigner(signing_keys(Settings(app_env="ci")), clock, timedelta(minutes=15))
    guard = app.state.guard = Guard(deps, tokens, None)
    app.state.identify = guard.identify
    app.state.refresh = RefreshService(deps, tokens, guard)
    app.state.owner_confirmation = OwnerConfirmation(deps)
    owner, sessions, idle = uuid7(), SessionService(deps), T0 - timedelta(days=200)
    async with db.transaction() as session:
        await session.execute(
            text(
                "INSERT INTO users (id, phone_e164, status, age_band, birth_date_enc, created_at,"
                " last_active_at) VALUES (:i, :p, 'active', '18_plus', 'sealed', :t, :t)"
            ),
            {"i": owner, "p": PHONE, "t": idle},
        )
        earlier = await sessions.create(
            session, Login(owner, "user", uuid4(), Device("ios", "1.0"), None)
        )
        device = Device("android", "1.4.0", "Pixel", "15")
        asked = await sessions.create(session, Login(owner, OWNER_CHECK, uuid4(), device, None))

    def bearer(issued: Any, scope: str) -> dict[str, str]:
        token = tokens.issue(owner, issued.session_id, scope, "18_plus")[0]
        return {"Authorization": f"Bearer {token}", "Idempotency-Key": str(uuid4())}

    async def rows(sql: str, **params: Any) -> list[Any]:
        async with db.transaction() as session:
            return list((await session.execute(text(sql), params)).all())

    transport = httpx2.ASGITransport(app=app)
    async with httpx2.AsyncClient(transport=transport, base_url="http://api") as client:
        yield SimpleNamespace(
            client=client,
            owner=owner,
            asking=bearer(asked, OWNER_CHECK),
            member=bearer(earlier, "user"),
            refresh_token=asked.refresh_token,
            rows=rows,
        )
    await db.dispose()


def claims(response: Any) -> dict[str, Any]:
    token = response.json()["access_token"]
    return dict(jwt.decode(token, options={"verify_signature": False}))


@pytest.mark.anyio
async def test_ac_auth_13_not_mine_suspends_the_old_account_and_opens_a_new_one(
    api: SimpleNamespace,
) -> None:
    answer = await api.client.post(URL, json={"decision": "not_mine"}, headers=api.asking)
    assert (answer.status_code, answer.json()) == (200, {"next_step": "dob"})
    (old,) = await api.rows(
        "SELECT status, status_reason, phone_e164 FROM users WHERE id = :i", i=api.owner
    )
    assert tuple(old) == ("suspended", "owner_unverified", None)
    live = "SELECT count(*) FROM sessions WHERE user_id = :i AND revoked_at IS NULL"
    assert (await api.rows(live, i=api.owner))[0][0] == 0
    refreshed = await api.client.post(
        "/api/v1/auth/refresh", json={"refresh_token": api.refresh_token}
    )
    holder = claims(refreshed)
    assert holder["sub"] != str(api.owner) and holder["scope"] == "pending"
    (new,) = await api.rows("SELECT status, phone_e164 FROM users WHERE id = :i", i=holder["sub"])
    assert tuple(new) == ("pending_verification", PHONE)
    stale = await api.client.get("/api/v1/me", headers=api.asking)
    assert stale.status_code == 401  # the session that asked is gone with the old account


@pytest.mark.anyio
async def test_mine_is_answered_once_then_refresh_gives_the_account_scope(
    api: SimpleNamespace,
) -> None:
    answer = await api.client.post(URL, json={"decision": "mine"}, headers=api.asking)
    replay = await api.client.post(URL, json={"decision": "mine"}, headers=api.asking)
    assert answer.json() == replay.json() == {"next_step": "none"}
    again = await api.client.post(
        URL, json={"decision": "not_mine"}, headers=api.asking | {"Idempotency-Key": str(uuid4())}
    )
    member = await api.client.post(URL, json={"decision": "mine"}, headers=api.member)
    for refused in (again, member):
        assert (refused.status_code, refused.json()["error"]["code"]) == (
            409,
            "STATE_TRANSITION_INVALID",
        )
    refreshed = await api.client.post(
        "/api/v1/auth/refresh", json={"refresh_token": api.refresh_token}
    )
    assert (claims(refreshed)["sub"], claims(refreshed)["scope"]) == (str(api.owner), "user")
    (owner,) = await api.rows("SELECT last_active_at FROM users WHERE id = :i", i=api.owner)
    assert owner.last_active_at == T0
