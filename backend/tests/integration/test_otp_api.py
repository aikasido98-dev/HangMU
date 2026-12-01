"""POST /auth/otp/start and /auth/otp/resend over HTTP (spec 10 §10.6, HM-AUTH-002, HM-AUTH-003,
AC-AUTH-02, TC-AUTH-001; P-F F.4 idempotency)."""

import asyncio
import statistics
import sys
import time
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
from app.modules.auth.login import LoginService
from app.modules.auth.otp import AuthDeps, OtpService
from app.modules.auth.sms import SinkSmsProvider, SmsSender
from app.modules.auth.tokens import TokenSigner, signing_keys
from hangmu_test_sinks.app import create_app as create_sink

from .conftest import alembic

T0 = datetime(2026, 11, 13, 9, 0, tzinfo=UTC)
START, RESEND, VERIFY = (
    "/api/v1/auth/otp/start",
    "/api/v1/auth/otp/resend",
    "/api/v1/auth/otp/verify",
)
KNOWN, UNKNOWN = "+84900000001", "+84900000002"  # fictional


@pytest.fixture
def anyio_backend() -> tuple[str, dict[str, Any]]:
    loop = {"loop_factory": asyncio.SelectorEventLoop} if sys.platform == "win32" else {}
    return ("asyncio", loop)


@pytest.fixture
async def api(fresh_database: str) -> AsyncIterator[SimpleNamespace]:
    alembic(fresh_database, "upgrade", "head")
    app = create_app(Settings(app_env="ci", database_url=fresh_database))
    await app.state.config.start()
    sink = httpx2.AsyncClient(
        transport=httpx2.ASGITransport(app=create_sink()), base_url="http://s"
    )
    providers = [SinkSmsProvider(name, "http://s", sink) for name in ("primary", "backup")]
    clock, db = FrozenClock(T0), app.state.database
    limiter = RateLimiter(FakeAsyncRedis(server=FakeServer()), app.state.config, clock)
    keys = key_material(Settings(app_env="ci"))
    sms = SmsSender(*providers)
    deps = AuthDeps(db, keys, app.state.config, clock, sms, limiter)
    app.state.otp = OtpService(deps)
    tokens = TokenSigner(signing_keys(Settings(app_env="ci")), clock, timedelta(minutes=15))
    app.state.login = LoginService(deps, app.state.otp, tokens)
    async with db.transaction() as session:
        await session.execute(
            text(
                "INSERT INTO users (id, phone_e164, status, created_at)"
                " VALUES (:i, :p, 'active', :t)"
            ),
            {"i": uuid7(), "p": KNOWN, "t": T0},
        )
    transport = httpx2.ASGITransport(app=app)
    async with httpx2.AsyncClient(transport=transport, base_url="http://api") as client:
        yield SimpleNamespace(client=client, sink=sink, clock=clock, app=app, db=db)
    await sink.aclose()
    await db.dispose()


def headers(installation: str, key: str | None = None) -> dict[str, str]:
    return {"Idempotency-Key": key or str(uuid4()), "X-Installation-Id": installation}


async def start(api: SimpleNamespace, phone: str, installation: str, key: str | None = None) -> Any:
    body = {"phone": phone, "installation_id": installation}
    return await api.client.post(START, json=body, headers=headers(installation, key))


@pytest.mark.anyio
async def test_hm_auth_003_numbers_with_and_without_an_account_get_the_same_answer(
    api: SimpleNamespace,
) -> None:
    known = await start(api, "0900 000 001", str(uuid4()))
    unknown = await start(api, "0900.000.002", str(uuid4()))
    assert known.status_code == unknown.status_code == 201
    assert set(known.json()) == set(unknown.json()) == {"challenge_id", "resend_after_seconds"}
    assert known.json()["resend_after_seconds"] == unknown.json()["resend_after_seconds"]
    texts = (await api.sink.get("/test/sms/messages")).json()
    assert sorted(m["to"] for m in texts) == [KNOWN, UNKNOWN]  # normalised to E.164


@pytest.mark.anyio
async def test_a_retried_start_replays_without_a_second_sms(api: SimpleNamespace) -> None:
    installation, key = str(uuid4()), str(uuid4())
    first = await start(api, KNOWN, installation, key)
    again = await start(api, KNOWN, installation, key)
    assert again.json() == first.json() and again.headers["Idempotent-Replayed"] == "true"
    assert len((await api.sink.get("/test/sms/messages")).json()) == 1


@pytest.mark.anyio
async def test_tc_auth_001_foreign_and_landline_numbers_are_refused_next_to_the_field(
    api: SimpleNamespace,
) -> None:
    for phone in ("+12025550123", "02438251234", "091234567"):
        response = await start(api, phone, str(uuid4()))
        assert response.status_code == 422
        error = response.json()["error"]
        assert error["code"] == "AUTH_PHONE_INVALID"
        assert error["details"] == {"fields": [{"field": "phone", "code": "INVALID"}]}


@pytest.mark.anyio
async def test_the_installation_and_the_key_are_required(api: SimpleNamespace) -> None:
    installation = str(uuid4())
    body = {"phone": KNOWN, "installation_id": installation}
    missing = await api.client.post(START, json=body, headers={"X-Installation-Id": installation})
    assert missing.json()["error"]["code"] == "IDEMPOTENCY_KEY_REQUIRED"
    other = await api.client.post(START, json=body, headers=headers(str(uuid4())))
    assert (other.status_code, other.json()["error"]["code"]) == (400, "BAD_REQUEST")


@pytest.mark.anyio
async def test_ac_auth_02_resend_waits_for_the_cooldown(api: SimpleNamespace) -> None:
    installation = str(uuid4())
    challenge = (await start(api, KNOWN, installation)).json()["challenge_id"]
    body = {"challenge_id": challenge}
    early = await api.client.post(RESEND, json=body, headers=headers(installation))
    assert (early.status_code, early.headers["Retry-After"]) == (429, "60")
    assert early.json()["error"]["code"] == "AUTH_OTP_RESEND_TOO_SOON"
    api.clock.advance(timedelta(seconds=60))
    later = await api.client.post(RESEND, json=body, headers=headers(installation))
    assert later.status_code == 201 and later.json()["challenge_id"] != challenge
    stranger = await api.client.post(RESEND, json=body, headers=headers(str(uuid4())))
    assert stranger.status_code == 404  # the old challenge is superseded, and not theirs


@pytest.mark.anyio
async def test_verify_signs_in_and_never_lets_tokens_be_cached(api: SimpleNamespace) -> None:
    installation = str(uuid4())
    challenge = (await start(api, KNOWN, installation)).json()["challenge_id"]
    code = (await api.sink.get("/test/sms/otp", params={"to": KNOWN})).json()["code"]
    device = {"platform": "android", "app_version": "1.0.0", "model": "Pixel 9"}
    body = {
        "challenge_id": challenge,
        "code": code,
        "installation_id": installation,
        "device": device,
    }
    wrong = await api.client.post(
        VERIFY, json={**body, "code": "999999" if code != "999999" else "888888"}
    )
    assert (wrong.status_code, wrong.json()["error"]["details"]) == (400, {"attempts_left": 4})
    done = await api.client.post(VERIFY, json=body)
    assert done.status_code == 200 and done.headers["Cache-Control"] == "no-store"
    assert set(done.json()) == {"access_token", "refresh_token", "expires_in", "next_step", "user"}
    assert (done.json()["next_step"], done.json()["user"]["status"]) == ("none", "active")
    again = await api.client.post(VERIFY, json=body)
    assert again.json()["error"]["code"] == "AUTH_OTP_INVALID"  # natural idempotency


@pytest.mark.anyio
async def test_cr_295_a_browser_signs_in_as_a_web_device(api: SimpleNamespace) -> None:
    installation = str(uuid4())
    challenge = (await start(api, KNOWN, installation)).json()["challenge_id"]
    code = (await api.sink.get("/test/sms/otp", params={"to": KNOWN})).json()["code"]
    device = {"platform": "web", "app_version": "1.0.0", "model": "Chrome", "os_version": "Windows"}
    body = {"challenge_id": challenge, "code": code, "installation_id": installation}
    done = await api.client.post(VERIFY, json=body | {"device": device})
    assert done.status_code == 200
    async with api.db.transaction() as session:
        row = (await session.execute(text("SELECT platform, device_model FROM sessions"))).one()
    assert tuple(row) == ("web", "Chrome")


@pytest.mark.anyio
async def test_tc_auth_002_the_answer_takes_as_long_with_or_without_an_account(
    api: SimpleNamespace,
) -> None:
    known = [f"09000001{n:02d}" for n in range(5)]
    async with api.db.transaction() as session:
        for typed in known:
            await session.execute(
                text(
                    "INSERT INTO users (id, phone_e164, status, created_at)"
                    " VALUES (:i, :p, 'active', :t)"
                ),
                {"i": uuid7(), "p": "+84" + typed[1:], "t": T0},
            )
    took: dict[str, list[float]] = {"known": [], "unknown": []}
    for n, typed in enumerate(known):
        for kind, phone in (("known", typed), ("unknown", f"09000002{n:02d}")):
            began = time.perf_counter()
            assert (await start(api, phone, str(uuid4()))).status_code == 201
            took[kind].append(time.perf_counter() - began)
    gap = abs(statistics.median(took["known"]) - statistics.median(took["unknown"]))
    assert gap < 0.05  # seconds, at p50


@pytest.mark.anyio
async def test_ac_auth_16_a_request_from_abroad_is_served_like_any_other(
    api: SimpleNamespace,
) -> None:
    abroad = httpx2.ASGITransport(app=api.app, client=("8.8.8.8", 40000))  # outside Viet Nam
    async with httpx2.AsyncClient(transport=abroad, base_url="http://api") as client:
        installation = str(uuid4())
        body = {"phone": "0900 000 003", "installation_id": installation}
        started = await client.post(START, json=body, headers=headers(installation))
    assert started.status_code == 201  # no geo-blocking (HM-AUTH-008)
