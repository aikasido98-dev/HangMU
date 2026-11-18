"""POST /me/phone-change and /me/phone-change/verify (spec 10 AUTH-14, HM-AUTH-015, TC-AUTH-011;
ASM-401)."""

import asyncio
import sys
from collections.abc import AsyncIterator
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from typing import Any
from uuid import uuid4, uuid7

import httpx2
import pytest
from fakeredis import FakeAsyncRedis, FakeServer
from sqlalchemy import text

from app.core.clock import FrozenClock
from app.core.crypto import key_material
from app.core.ratelimit import RateLimiter
from app.core.settings import Settings
from app.main import create_app
from app.modules.auth.guard import Guard
from app.modules.auth.otp import AuthDeps, OtpService
from app.modules.auth.phone_change import PhoneChange
from app.modules.auth.sessions import Device, Login, SessionService
from app.modules.auth.sms import SinkSmsProvider, SmsSender
from app.modules.auth.tokens import TokenSigner, signing_keys
from hangmu_test_sinks.app import create_app as create_sink

from .conftest import alembic

T0 = datetime(2026, 11, 18, 9, 0, tzinfo=UTC)
OLD, NEW, TAKEN = "+84900000011", "+84912345678", "+84900000099"  # fictional
START, VERIFY = "/api/v1/me/phone-change", "/api/v1/me/phone-change/verify"


@pytest.fixture
def anyio_backend() -> tuple[str, dict[str, Any]]:
    loop = {"loop_factory": asyncio.SelectorEventLoop} if sys.platform == "win32" else {}
    return ("asyncio", loop)


@pytest.fixture
async def api(fresh_database: str) -> AsyncIterator[SimpleNamespace]:
    """A member signed in on two devices, and another account holding TAKEN."""
    alembic(fresh_database, "upgrade", "head")
    app = create_app(Settings(app_env="ci", database_url=fresh_database))
    await app.state.config.start()
    sink = httpx2.AsyncClient(
        transport=httpx2.ASGITransport(app=create_sink()), base_url="http://s"
    )
    clock, db = FrozenClock(T0), app.state.database
    sms = SmsSender(*(SinkSmsProvider(name, "http://s", sink) for name in ("primary", "backup")))
    limiter = RateLimiter(FakeAsyncRedis(server=FakeServer()), app.state.config, clock)
    deps = AuthDeps(db, key_material(Settings(app_env="ci")), app.state.config, clock, sms, limiter)
    tokens = TokenSigner(signing_keys(Settings(app_env="ci")), clock, timedelta(minutes=15))
    app.state.guard = Guard(deps, tokens, None)
    app.state.identify = app.state.guard.identify
    app.state.phone_change = PhoneChange(deps, OtpService(deps))
    member, sessions = uuid7(), SessionService(deps)
    async with db.transaction() as session:
        for user, phone in ((member, OLD), (uuid7(), TAKEN)):
            await session.execute(
                text(
                    "INSERT INTO users (id, phone_e164, status, created_at)"
                    " VALUES (:i, :p, 'active', :t)"
                ),
                {"i": user, "p": phone, "t": T0},
            )
        here, other = [
            await sessions.create(
                session, Login(member, "user", uuid4(), Device("ios", "1.0"), None)
            )
            for _ in range(2)
        ]

    async def code(phone: str) -> str:
        return str((await sink.get("/test/sms/otp", params={"to": phone})).json()["code"])

    async def rows(sql: str) -> list[Any]:
        async with db.transaction() as session:
            return list((await session.execute(text(sql), {"m": member})).all())

    token = tokens.issue(member, here.session_id, "user", "18_plus")[0]
    transport = httpx2.ASGITransport(app=app)
    async with httpx2.AsyncClient(transport=transport, base_url="http://api") as client:
        yield SimpleNamespace(
            client=client,
            clock=clock,
            code=code,
            rows=rows,
            other=other.session_id,
            auth=lambda: {"Authorization": f"Bearer {token}", "Idempotency-Key": str(uuid4())},
        )
    await sink.aclose()
    await db.dispose()


async def change(api: SimpleNamespace, new_phone: str) -> Any:
    started = await api.client.post(START, json={"new_phone": new_phone}, headers=api.auth())
    assert started.status_code == 200, started.json()
    return started.json()["challenge_ids"]


@pytest.mark.anyio
async def test_step_1_sends_one_code_to_each_number(api: SimpleNamespace) -> None:
    same = await api.client.post(START, json={"new_phone": OLD}, headers=api.auth())
    assert (same.status_code, same.json()["error"]["code"]) == (422, "AUTH_PHONE_INVALID")
    ids = await change(api, "0912 345 678")
    assert ids["new"] != ids["old"]
    assert len(await api.code(NEW)) == len(await api.code(OLD)) == 6
