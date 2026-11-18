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


@pytest.mark.anyio
async def test_tc_auth_011_both_codes_change_the_number_and_end_other_sessions(
    api: SimpleNamespace,
) -> None:
    ids = await change(api, "0912 345 678")
    right = {"new": await api.code(NEW), "old": await api.code(OLD)}
    wrong = right | {"old": "000000" if right["old"] != "000000" else "111111"}
    missed = await api.client.post(
        VERIFY, json={"challenge_ids": ids, "codes": wrong}, headers=api.auth()
    )
    assert (missed.status_code, missed.json()["error"]["code"]) == (400, "AUTH_OTP_INVALID")
    done = await api.client.post(
        VERIFY, json={"challenge_ids": ids, "codes": right}, headers=api.auth()
    )
    assert (done.status_code, done.content) == (204, b"")
    assert await api.rows("SELECT phone_e164 FROM users WHERE id = :m") == [(NEW,)]
    ended = await api.rows(
        "SELECT revoke_reason FROM sessions WHERE user_id = :m AND revoked_at IS NOT NULL"
    )
    assert ended == [("phone_changed",)]
    events = await api.rows("SELECT event_type FROM outbox_events WHERE aggregate_id = :m")
    assert ("user.phone_changed",) in events


@pytest.mark.anyio
async def test_tc_auth_011_a_number_of_another_account_gets_the_generic_refusal(
    api: SimpleNamespace,
) -> None:
    ids = await change(api, TAKEN)
    codes = {"new": await api.code(TAKEN), "old": await api.code(OLD)}
    refused = await api.client.post(
        VERIFY, json={"challenge_ids": ids, "codes": codes}, headers=api.auth()
    )
    assert (refused.status_code, refused.json()["error"]["code"]) == (422, "AUTH_PHONE_INVALID")
    assert await api.rows("SELECT phone_e164 FROM users WHERE id = :m") == [(OLD,)]
    assert await api.rows("SELECT id FROM sessions WHERE revoked_at IS NOT NULL") == []
