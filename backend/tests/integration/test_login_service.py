"""OTP verify on PostgreSQL with the SMS sink (spec 10 AC-AUTH-01, AC-AUTH-02, AC-AUTH-13,
AC-AUTH-14, TC-AUTH-003, TC-AUTH-004, HM-AUTH-204)."""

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
from fakeredis import FakeAsyncRedis, FakeServer
from sqlalchemy import text

from app.core.clock import FrozenClock
from app.core.config import ConfigService, MemoryConfigSource, Registry
from app.core.crypto import key_material
from app.core.db import Database
from app.core.errors import AppError
from app.core.ratelimit import RateLimiter
from app.core.settings import Settings
from app.modules.auth.login import LoginService, VerifyRequest
from app.modules.auth.otp import AuthDeps, OtpRequest, OtpService
from app.modules.auth.review import ReviewAccounts
from app.modules.auth.sessions import Device
from app.modules.auth.sms import SinkSmsProvider, SmsSender
from app.modules.auth.tokens import TokenSigner, signing_keys
from hangmu_test_sinks.app import create_app as create_sink

from .conftest import alembic

REGISTRY = Registry.load(Settings(app_env="ci").config_dir, "ci")
T0 = datetime(2026, 11, 13, 9, 0, tzinfo=UTC)
PHONE = "+84900000001"  # fictional
DEVICE = Device("ios", "1.0.0", "iPhone 17", "26.1")
INVITE = "BETA-HU-CAU-01"  # fictional invite code


@pytest.fixture
def anyio_backend() -> tuple[str, dict[str, Any]]:
    loop = {"loop_factory": asyncio.SelectorEventLoop} if sys.platform == "win32" else {}
    return ("asyncio", loop)


@pytest.fixture
async def env(fresh_database: str) -> AsyncIterator[SimpleNamespace]:
    alembic(fresh_database, "upgrade", "head")
    db, clock = Database(fresh_database), FrozenClock(T0)
    source = MemoryConfigSource()
    config = ConfigService(REGISTRY, source, clock)
    await config.start()
    sink = httpx2.AsyncClient(
        transport=httpx2.ASGITransport(app=create_sink()), base_url="http://s"
    )
    sms = SmsSender(*(SinkSmsProvider(n, "http://s", sink) for n in ("primary", "backup")))
    keys = key_material(Settings(app_env="ci"))
    deps = AuthDeps(
        db,
        keys,
        config,
        clock,
        sms,
        RateLimiter(FakeAsyncRedis(server=FakeServer()), config, clock),
    )
    otp = OtpService(deps)
    tokens = TokenSigner(signing_keys(Settings(app_env="ci")), clock, timedelta(minutes=15))
    async with db.transaction() as session:
        await session.execute(
            text(
                "INSERT INTO beta_invites (id, code_hash, max_uses, created_at)"
                " VALUES (:i, :c, 5, :t)"
            ),
            {"i": uuid7(), "c": keys.phone.digest("invite", INVITE), "t": T0},
        )
    yield SimpleNamespace(
        db=db,
        clock=clock,
        sink=sink,
        otp=otp,
        login=LoginService(deps, otp, tokens),
        config=config,
        source=source,
        reviews=ReviewAccounts(deps, otp),
    )
    await sink.aclose()
    await db.dispose()


async def challenge(env: SimpleNamespace, invite: str | None = INVITE) -> tuple[Any, str, Any]:
    installation = uuid4()
    started = await env.otp.start(OtpRequest(PHONE, installation, "203.0.113.7", invite))
    code = (await env.sink.get("/test/sms/otp", params={"to": PHONE})).json()["code"]
    return started.challenge_id, code, installation


def verify(env: SimpleNamespace, challenge_id: Any, code: str, installation: Any) -> Any:
    return env.login.verify(VerifyRequest(challenge_id, code, installation, DEVICE, "203.0.113.7"))


async def refused(call: Any) -> AppError:
    with pytest.raises(AppError) as failed:
        await call
    return failed.value


async def sql(env: SimpleNamespace, statement: str, **params: Any) -> list[Any]:
    async with env.db.transaction() as session:
        result = await session.execute(text(statement), params)
        return list(result.all()) if result.returns_rows else []


async def add_user(env: SimpleNamespace, **columns: Any) -> Any:
    user = uuid7()
    row = {"id": user, "phone_e164": PHONE, "status": "active", "created_at": T0, **columns}
    names = ", ".join(row)
    await sql(env, f"INSERT INTO users ({names}) VALUES ({', '.join(':' + k for k in row)})", **row)
    return user


@pytest.mark.anyio
async def test_ac_auth_01_a_new_number_becomes_a_pending_account(env: SimpleNamespace) -> None:
    challenge_id, code, installation = await challenge(env)
    logged_in = await verify(env, challenge_id, code, installation)
    assert (logged_in.status, logged_in.next_step) == ("pending_verification", "dob")
    claims = jwt.decode(logged_in.access_token, options={"verify_signature": False})
    assert (claims["scope"], claims["age_band"]) == ("pending", "unknown")
    assert logged_in.expires_in == 15 * 60 and logged_in.refresh_token
    (invite,) = await sql(env, "SELECT used_count FROM beta_invites")
    assert invite.used_count == 1
    again = await refused(verify(env, challenge_id, code, installation))
    assert again.code == "AUTH_OTP_INVALID"  # a used code (AC-AUTH-02)


@pytest.mark.anyio
async def test_ac_auth_14_a_new_number_needs_an_invite(env: SimpleNamespace) -> None:
    challenge_id, code, installation = await challenge(env, invite=None)
    assert (
        await refused(verify(env, challenge_id, code, installation))
    ).code == "AUTH_INVITE_INVALID"
    assert await sql(env, "SELECT id FROM users") == []


@pytest.mark.anyio
async def test_ac_auth_14_a_full_beta_puts_the_number_on_the_waitlist(
    env: SimpleNamespace,
) -> None:
    async def beta_places(places: int) -> None:
        env.source.values["beta.max_active_users"] = places
        await env.config.refresh()

    waiting = "SELECT phone_hash, invite_id FROM beta_waitlist"
    first = await challenge(env)
    await beta_places(0)
    assert (await refused(verify(env, *first))).code == "AUTH_BETA_FULL"
    env.clock.advance(timedelta(hours=1, seconds=1))
    again = env.otp.start(OtpRequest(PHONE, uuid4(), "203.0.113.7", INVITE))
    assert (await refused(again)).code == "AUTH_BETA_FULL"
    (entry,) = await sql(env, waiting)
    assert entry.invite_id is not None and PHONE not in entry.phone_hash
    await beta_places(500)
    env.clock.advance(timedelta(minutes=1))
    assert (await verify(env, *await challenge(env))).status == "pending_verification"
    assert await sql(env, waiting) == []


@pytest.mark.anyio
async def test_hm_auth_009_a_pending_account_resumes_at_its_step(env: SimpleNamespace) -> None:
    pending = {"status": "pending_verification", "birth_date_enc": "sealed", "last_active_at": T0}
    user = await add_user(env, age_band="13_15", **pending)
    assert (await verify(env, *await challenge(env, invite=None))).next_step == "guardian"
    await sql(env, "UPDATE users SET age_band = '18_plus' WHERE id = :i", i=user)
    env.clock.advance(timedelta(minutes=2))
    assert (await verify(env, *await challenge(env, invite=None))).next_step == "consents"


@pytest.mark.anyio
async def test_an_existing_member_signs_in_with_the_user_scope(env: SimpleNamespace) -> None:
    user = await add_user(env, age_band="18_plus", last_active_at=T0 - timedelta(days=3))
    challenge_id, code, installation = await challenge(env, invite=None)
    logged_in = await verify(env, challenge_id, code, installation)
    assert (logged_in.user_id, logged_in.next_step) == (user, "none")
    claims = jwt.decode(logged_in.access_token, options={"verify_signature": False})
    assert (claims["scope"], claims["age_band"]) == ("user", "18_plus")


@pytest.mark.anyio
async def test_tc_auth_003_five_wrong_codes_lock_the_challenge(env: SimpleNamespace) -> None:
    challenge_id, code, installation = await challenge(env)
    wrong = "000000" if code != "000000" else "111111"
    for left in (4, 3, 2, 1):
        error = await refused(verify(env, challenge_id, wrong, installation))
        assert (error.code, error.details) == ("AUTH_OTP_INVALID", {"attempts_left": left})
    assert (await refused(verify(env, challenge_id, wrong, installation))).code == "AUTH_OTP_LOCKED"
    assert (await refused(verify(env, challenge_id, code, installation))).code == "AUTH_OTP_LOCKED"


@pytest.mark.anyio
async def test_tc_auth_004_a_code_works_at_299_seconds_not_at_301(env: SimpleNamespace) -> None:
    first, code, installation = await challenge(env)
    env.clock.advance(timedelta(seconds=299))
    assert (await verify(env, first, code, installation)).next_step == "dob"
    env.clock.advance(timedelta(seconds=60))
    second, code, installation = await challenge(env)
    env.clock.advance(timedelta(seconds=301))
    assert (await refused(verify(env, second, code, installation))).code == "AUTH_OTP_INVALID"


@pytest.mark.anyio
async def test_a_superseded_or_foreign_challenge_is_refused(env: SimpleNamespace) -> None:
    old, old_code, installation = await challenge(env)
    env.clock.advance(timedelta(seconds=60))
    await challenge(env)
    assert (await refused(verify(env, old, old_code, installation))).code == "AUTH_OTP_INVALID"
    assert (await refused(verify(env, old, old_code, uuid4()))).code == "AUTH_OTP_INVALID"


@pytest.mark.anyio
async def test_ac_auth_13_an_idle_number_on_a_new_device_asks_who_owns_it(
    env: SimpleNamespace,
) -> None:
    idle_since = T0 - timedelta(days=120)
    owner = await add_user(env, last_active_at=idle_since)
    challenge_id, code, installation = await challenge(env, invite=None)
    logged_in = await verify(env, challenge_id, code, installation)
    assert logged_in.next_step == "confirm_owner"
    claims = jwt.decode(logged_in.access_token, options={"verify_signature": False})
    assert claims["scope"] == "pending.owner_check"  # ASM-399
    env.clock.advance(timedelta(seconds=60))
    started = await env.otp.start(OtpRequest(PHONE, installation, "203.0.113.7", None))
    code = (await env.sink.get("/test/sms/otp", params={"to": PHONE})).json()["code"]
    again = await verify(env, started.challenge_id, code, installation)
    assert again.next_step == "confirm_owner"  # no answer yet: the same device is asked again
    (row,) = await sql(env, "SELECT last_active_at FROM users WHERE id = :i", i=owner)
    assert row.last_active_at == idle_since


@pytest.mark.anyio
async def test_hm_auth_204_a_suspended_member_gets_the_limited_scope(env: SimpleNamespace) -> None:
    await add_user(env, status="suspended", last_active_at=T0)
    challenge_id, code, installation = await challenge(env, invite=None)
    logged_in = await verify(env, challenge_id, code, installation)
    claims = jwt.decode(logged_in.access_token, options={"verify_signature": False})
    assert (claims["scope"], logged_in.status) == ("limited.suspended", "suspended")


@pytest.mark.anyio
async def test_ac_auth_15_a_store_review_account_signs_in_with_its_static_code(
    env: SimpleNamespace,
) -> None:
    reviewer = await add_user(env, last_active_at=T0 - timedelta(days=120))
    code = await env.reviews.rotate(reviewer)
    installation = uuid4()
    started = await env.otp.start(OtpRequest(PHONE, installation, "203.0.113.7", None))
    assert (await env.sink.get("/test/sms/messages")).json() == []  # no SMS at all
    logged_in = await verify(env, started.challenge_id, code, installation)
    assert (logged_in.user_id, logged_in.next_step) == (reviewer, "none")  # never asked AUTH-13
    logins = "SELECT target_id FROM audit_logs WHERE action = 'auth.review_account_login'"
    assert await sql(env, logins) == [(str(reviewer),)]
    other = "+84900000002"
    started = await env.otp.start(OtpRequest(other, installation, "203.0.113.7", None))
    elsewhere = await refused(verify(env, started.challenge_id, code, installation))
    assert elsewhere.code == "AUTH_OTP_INVALID"  # the static code is for its own number only
    assert (await sql(env, "SELECT count(*) FROM users"))[0][0] == 1
