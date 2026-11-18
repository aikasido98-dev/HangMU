"""OTP start and resend on PostgreSQL with the SMS sink (spec 10 HM-AUTH-003…007, AC-AUTH-02,
AC-AUTH-14, TC-AUTH-005; ASM-392)."""

import asyncio
import sys
from collections.abc import AsyncIterator
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from typing import Any
from uuid import UUID, uuid4, uuid7

import httpx2
import pytest
from fakeredis import FakeAsyncRedis, FakeServer
from sqlalchemy import text

from app.core.clock import FrozenClock
from app.core.config import ConfigService, MemoryConfigSource, Registry
from app.core.crypto import key_material
from app.core.db import Database
from app.core.errors import AppError, CoreError
from app.core.ratelimit import RateLimiter
from app.core.settings import Settings
from app.modules.auth.otp import AuthDeps, OtpRequest, OtpService
from app.modules.auth.sms import SinkSmsProvider, SmsSender
from hangmu_test_sinks.app import create_app as create_sink

from .conftest import alembic

REGISTRY = Registry.load(Settings(app_env="ci").config_dir, "ci")
T0 = datetime(2026, 11, 12, 11, 0, tzinfo=UTC)
PHONE = "+84900000001"  # fictional; messages only ever reach the sink
DEVICE = uuid4()


@pytest.fixture
def anyio_backend() -> tuple[str, dict[str, Any]]:
    return (
        "asyncio",
        {"loop_factory": asyncio.SelectorEventLoop} if sys.platform == "win32" else {},
    )


@pytest.fixture
async def env(fresh_database: str) -> AsyncIterator[SimpleNamespace]:
    alembic(fresh_database, "upgrade", "head")
    db, clock, source = Database(fresh_database), FrozenClock(T0), MemoryConfigSource()
    config = ConfigService(REGISTRY, source, clock)
    await config.start()
    sink = httpx2.AsyncClient(
        transport=httpx2.ASGITransport(app=create_sink()), base_url="http://s"
    )
    sms = SmsSender(
        SinkSmsProvider("primary", "http://s", sink), SinkSmsProvider("backup", "http://s", sink)
    )
    limiter = RateLimiter(FakeAsyncRedis(server=FakeServer()), config, clock)
    keys = key_material(Settings(app_env="ci"))
    otp = OtpService(AuthDeps(db, keys, config, clock, sms, limiter))
    yield SimpleNamespace(
        db=db, clock=clock, source=source, config=config, sink=sink, otp=otp, keys=keys
    )
    await sink.aclose()
    await db.dispose()


def start(env: SimpleNamespace, **changes: Any) -> Any:
    return env.otp.start(OtpRequest(PHONE, DEVICE, "203.0.113.7", **changes))


async def row(env: SimpleNamespace, challenge_id: UUID) -> Any:
    async with env.db.transaction() as session:
        query = text("SELECT * FROM otp_challenges WHERE id = :id")
        return (await session.execute(query, {"id": challenge_id})).one()


async def code_of(env: SimpleNamespace) -> str:
    return str((await env.sink.get("/test/sms/otp", params={"to": PHONE})).json()["code"])


async def failure(call: Any) -> AppError:
    with pytest.raises(AppError) as failed:
        await call
    return failed.value


@pytest.mark.anyio
async def test_a_challenge_keeps_hashes_and_the_sms_carries_the_code(env: SimpleNamespace) -> None:
    started = await start(env)
    assert started.resend_after_seconds == 60
    stored = await row(env, started.challenge_id)
    code = await code_of(env)
    assert (stored.status, stored.sent_via, len(code)) == ("pending", "primary", 6)
    assert stored.expires_at == T0 + timedelta(seconds=300)
    assert PHONE not in str(stored._mapping) and code not in str(stored._mapping)
    assert stored.code_hmac == env.otp.code_hmac(started.challenge_id, code)
    assert env.otp.phone_of(started.challenge_id, stored.phone_enc) == PHONE
    message = (await env.sink.get("/test/sms/messages", params={"to": PHONE})).json()[0]
    assert message["text"].isascii() and len(message["text"]) <= 160  # one unaccented segment


@pytest.mark.anyio
async def test_ac_auth_02_a_new_code_needs_the_cooldown_and_supersedes_the_old(
    env: SimpleNamespace,
) -> None:
    first = await start(env)
    too_soon = await failure(start(env))
    assert (too_soon.code, too_soon.headers) == ("AUTH_OTP_RESEND_TOO_SOON", {"Retry-After": "60"})
    env.clock.advance(timedelta(seconds=60))
    second = await start(env)
    assert (await row(env, first.challenge_id)).status == "superseded"
    assert (await row(env, second.challenge_id)).status == "pending"


@pytest.mark.anyio
async def test_ac_auth_02_more_than_three_codes_an_hour_are_refused(env: SimpleNamespace) -> None:
    for _ in range(3):
        await start(env)
        env.clock.advance(timedelta(seconds=61))
    limited = await failure(start(env))
    assert limited.code == CoreError.RATE_LIMITED
    assert limited.details is not None and limited.details["limit_class"] == "otp"


@pytest.mark.anyio
async def test_tc_auth_005_a_failed_delivery_moves_the_resend_to_the_backup(
    env: SimpleNamespace,
) -> None:
    await env.sink.put("/test/sms/providers/primary", json={"mode": "dlr_failed"})
    first = await start(env)
    env.clock.advance(timedelta(seconds=60))
    resent = await env.otp.resend(first.challenge_id, DEVICE, "203.0.113.7")
    assert (await row(env, resent.challenge_id)).sent_via == "backup"
    assert (await row(env, first.challenge_id)).status == "superseded"
    other_device = await failure(env.otp.resend(resent.challenge_id, uuid4(), None))
    assert other_device.code == CoreError.NOT_FOUND


@pytest.mark.anyio
async def test_ac_auth_14_invites_are_checked_on_their_own(env: SimpleNamespace) -> None:
    code_hash = env.keys.phone.digest("invite", "HANGMU-BETA-01")
    async with env.db.transaction() as session:
        await session.execute(
            text(
                "INSERT INTO beta_invites (id, code_hash, max_uses, created_at)"
                " VALUES (:i, :c, 5, :t)"
            ),
            {"i": uuid7(), "c": code_hash, "t": T0},
        )
    started = await start(env, invite_code=" hangmu-beta-01 ")
    assert (await row(env, started.challenge_id)).invite_id is not None
    env.clock.advance(timedelta(seconds=60))
    assert (await failure(start(env, invite_code="WRONG"))).code == "AUTH_INVITE_INVALID"
    env.source.values["beta.max_active_users"] = 0
    await env.config.refresh()
    assert (await failure(start(env, invite_code="HANGMU-BETA-01"))).code == "AUTH_BETA_FULL"
    async with env.db.transaction() as session:
        waiting = (await session.execute(text("SELECT count(*) FROM beta_waitlist"))).scalar_one()
    assert waiting == 1  # AC-AUTH-14 (ASM-398)


@pytest.mark.anyio
async def test_no_aggregator_left_is_an_upstream_error(env: SimpleNamespace) -> None:
    await env.sink.put("/test/sms/providers/primary", json={"mode": "down"})
    await env.sink.put("/test/sms/providers/backup", json={"mode": "error"})
    assert (await failure(start(env))).code == CoreError.UPSTREAM_UNAVAILABLE
    async with env.db.transaction() as session:
        statuses = (
            (await session.execute(text("SELECT status FROM otp_challenges"))).scalars().all()
        )
    assert statuses == ["expired"]


@pytest.mark.anyio
async def test_tc_auth_010_one_installation_pumping_many_numbers_is_stopped_and_alerts(
    env: SimpleNamespace, caplog: pytest.LogCaptureFixture
) -> None:
    for n in range(30):  # ratelimit.auth.per_ip_device_per_hour, whatever the IP
        await env.otp.start(OtpRequest(f"+849100{n:05d}", DEVICE, f"198.51.100.{n}"))
    blocked = await failure(env.otp.start(OtpRequest("+84919999999", DEVICE, "198.51.100.99")))
    assert blocked.code == "RATE_LIMITED"
    assert await env.otp.sms_surge()  # 30 SMS this hour against none on the 7 days before
    assert [r for r in caplog.records if getattr(r, "alert", None) == "sms_volume_surge"]


@pytest.mark.anyio
async def test_during_a_surge_each_code_of_a_device_waits_twice_as_long(
    env: SimpleNamespace,
) -> None:
    async with env.db.transaction() as session:
        await session.execute(
            text("INSERT INTO sms_hourly_volume (hour_start, sent) VALUES (:h, 40), (:d, 12)"),
            {"h": T0, "d": T0 - timedelta(days=1)},  # 40 > 3 x 12/7 and >= 30 (DEC-063)
        )
    await env.otp.start(OtpRequest("+84910000001", DEVICE, None))
    second = await failure(env.otp.start(OtpRequest("+84910000002", DEVICE, None)))
    assert (second.code, second.headers) == ("RATE_LIMITED", {"Retry-After": "60"})
    env.clock.advance(timedelta(seconds=60))
    await env.otp.start(OtpRequest("+84910000002", DEVICE, None))
    third = await failure(env.otp.start(OtpRequest("+84910000003", DEVICE, None)))
    assert third.headers == {"Retry-After": "120"}
    assert (await env.otp.start(OtpRequest("+84910000003", uuid4(), None))).challenge_id
