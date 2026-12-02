"""Rate limits (spec 03 §3.2.3, P-F HM-API-214, P-N1 §N.2) on fakeredis, which runs the script in
Lua 5.1 like Redis."""

import asyncio
import base64
import socket
import sys
import time
from collections.abc import Awaitable, Callable
from datetime import UTC, datetime, timedelta

import pytest
from fakeredis import FakeAsyncRedis, FakeServer
from fastapi.testclient import TestClient
from pydantic import SecretStr
from starlette.requests import HTTPConnection

from app.core.clock import FrozenClock
from app.core.config import ConfigService, MemoryConfigSource, Registry
from app.core.errors import AppError, CoreError
from app.core.ratelimit import (
    BREAKER,
    CALLER_RULES,
    Bucket,
    LimitClass,
    RateLimiter,
    Rule,
    caller_subject,
)
from app.core.settings import Settings
from app.main import _redis, create_app

SETTINGS = Settings(app_env="ci")
REGISTRY = Registry.load(SETTINGS.config_dir, "ci")
T0 = datetime(2026, 11, 12, 11, 0, 0, tzinfo=UTC)
READ = CALLER_RULES[LimitClass.READ]  # ratelimit.read.per_minute
UPLOAD = CALLER_RULES[LimitClass.UPLOAD]  # ratelimit.upload.per_hour

Scenario = Callable[[RateLimiter, FrozenClock, FakeServer], Awaitable[None]]


def run(scenario: Scenario, **limits: int) -> None:
    async def main() -> None:
        clock = FrozenClock(T0)
        source = MemoryConfigSource()
        source.values.update({f"ratelimit.{k.replace('__', '.')}": v for k, v in limits.items()})
        config = ConfigService(REGISTRY, source, clock)
        await config.start()
        server = FakeServer()
        await scenario(RateLimiter(FakeAsyncRedis(server=server), config, clock), clock, server)

    asyncio.run(main())


async def allowed(limiter: RateLimiter, buckets: list[Bucket]) -> bool:
    decision = await limiter.hit(LimitClass.READ, buckets)
    assert decision is not None
    return decision.allowed


def test_sliding_window_blocks_until_the_oldest_slice_leaves() -> None:
    async def scenario(limiter: RateLimiter, clock: FrozenClock, _: FakeServer) -> None:
        bucket = [Bucket(READ, "user:1")]
        decisions = [await limiter.check(LimitClass.READ, bucket) for _ in range(3)]
        assert [d.remaining for d in decisions if d is not None] == [2, 1, 0]
        clock.advance(timedelta(seconds=30))
        with pytest.raises(AppError) as denied:
            await limiter.check(LimitClass.READ, bucket)
        error = denied.value
        assert error.code == CoreError.RATE_LIMITED
        # hits at T0 count until T0 + 61 s: one 1-second slice late, never early
        assert error.details == {"limit_class": "read", "retry_after_seconds": 31}
        assert error.headers is not None
        assert (error.headers["Retry-After"], error.headers["RateLimit-Remaining"]) == ("31", "0")
        clock.advance(timedelta(seconds=30, milliseconds=999))
        assert not await allowed(limiter, bucket)
        clock.advance(timedelta(milliseconds=1))
        assert await allowed(limiter, bucket)

    run(scenario, read__per_minute=3)


def test_denied_requests_are_not_counted() -> None:
    async def scenario(limiter: RateLimiter, clock: FrozenClock, _: FakeServer) -> None:
        bucket = [Bucket(READ, "user:1")]
        for _ in range(2):
            await limiter.check(LimitClass.READ, bucket)
        for _ in range(5):
            assert not await allowed(limiter, bucket)
        clock.advance(timedelta(seconds=61))
        decision = await limiter.check(LimitClass.READ, bucket)
        assert decision is not None
        assert decision.remaining == 1

    run(scenario, read__per_minute=2)


def test_every_bucket_must_allow_and_a_denied_hit_counts_nowhere() -> None:
    async def scenario(limiter: RateLimiter, *_: object) -> None:
        tight, loose = Bucket(READ, "user:1"), Bucket(UPLOAD, "user:1")
        decision = await limiter.check(LimitClass.READ, [tight, loose])
        assert decision is not None  # the bucket with the least room is reported
        assert (decision.limit, decision.remaining) == (2, 1)
        await limiter.check(LimitClass.READ, [tight, loose])
        with pytest.raises(AppError):
            await limiter.check(LimitClass.READ, [tight, loose])
        decision = await limiter.check(LimitClass.UPLOAD, [loose])
        assert decision is not None
        assert decision.remaining == 2  # 5 − (2 allowed together + this one)

    run(scenario, read__per_minute=2, upload__per_hour=5)


def test_hour_windows_use_one_minute_slices() -> None:
    async def scenario(limiter: RateLimiter, clock: FrozenClock, _: FakeServer) -> None:
        bucket = [Bucket(UPLOAD, "user:1")]
        await limiter.check(LimitClass.UPLOAD, bucket)
        clock.advance(timedelta(minutes=10, seconds=20))
        decision = await limiter.check(LimitClass.UPLOAD, bucket)
        assert decision is not None
        # the first hit's 1-minute slice stops counting at T0 + 61 min
        assert decision.reset_seconds == 61 * 60 - 620
        with pytest.raises(AppError) as denied:
            await limiter.check(LimitClass.UPLOAD, bucket)
        assert denied.value.details == {"limit_class": "upload", "retry_after_seconds": 3040}

    run(scenario, upload__per_hour=2)


def test_lost_redis_fails_open_except_auth_and_otp() -> None:
    async def scenario(limiter: RateLimiter, clock: FrozenClock, server: FakeServer) -> None:
        server.connected = False
        assert await limiter.check(LimitClass.READ, [Bucket(READ, "user:1")]) is None
        with pytest.raises(AppError) as closed:
            await limiter.check(LimitClass.AUTH, [Bucket(READ, "anon:x")])
        assert closed.value.code == CoreError.SERVICE_UNAVAILABLE
        server.connected = True
        assert await limiter.hit(LimitClass.READ, [Bucket(READ, "user:1")]) is None  # breaker
        clock.advance(BREAKER)
        assert await limiter.hit(LimitClass.READ, [Bucket(READ, "user:1")]) is not None

    run(scenario)


def test_rules_need_whole_second_windows_or_whole_minutes() -> None:
    for window in (timedelta(milliseconds=500), timedelta(seconds=90)):
        with pytest.raises(ValueError, match="window"):
            Rule("ratelimit.read.per_minute", window)
    assert Rule("x", timedelta(seconds=10)).slice_ms == 1000
    assert Rule("x", timedelta(hours=1)).slice_ms == 60_000


def test_unreachable_redis_fails_open_without_stalling() -> None:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]  # closed again: nothing listens there
    settings = Settings(app_env="ci", redis_url=f"redis://127.0.0.1:{port}/0")

    async def main() -> float:
        clock = FrozenClock(T0)
        config = ConfigService(REGISTRY, MemoryConfigSource(), clock)
        await config.start()
        redis = _redis(settings)
        assert redis is not None
        limiter = RateLimiter(redis, config, clock)
        started = time.monotonic()
        assert await limiter.check(LimitClass.READ, [Bucket(READ, "user:1")]) is None
        elapsed = time.monotonic() - started
        await redis.aclose()
        return elapsed

    # The API runs on a selector loop (uvicorn with --reload or workers on Windows, uvloop or
    # selector on Linux). Windows' default proactor loop cancels a timed-out connect only once
    # the system gives up on it, about 2 s on a busy machine: that measures Windows, not us.
    loop = asyncio.SelectorEventLoop if sys.platform == "win32" else None
    elapsed = asyncio.run(main(), loop_factory=loop)
    assert elapsed < 2  # two short attempts, no multi-second backoff


def test_redis_is_required_outside_local_and_ci() -> None:
    keys = SecretStr("k:" + base64.urlsafe_b64encode(bytes(32)).decode())
    with pytest.raises(RuntimeError, match="REDIS_URL"):
        create_app(Settings(app_env="staging", cursor_keys=keys))
    assert create_app(SETTINGS).state.rate_limiter is None  # ci without Redis: limits are off


def test_rest_counts_the_route_class_and_reports_headers() -> None:
    app = create_app(SETTINGS, redis=FakeAsyncRedis(server=FakeServer()))
    with TestClient(app) as client:
        first = client.get("/api/v1/config")
        assert first.status_code == 200
        assert first.headers["RateLimit-Limit"] == str(REGISTRY.value(READ.limit_key))
        assert int(first.headers["RateLimit-Remaining"]) == REGISTRY.value(READ.limit_key) - 1
        assert 60 <= int(first.headers["RateLimit-Reset"]) <= 61
        etag = first.headers["ETag"]
        cached = client.get("/api/v1/config", headers={"If-None-Match": etag})
        assert cached.status_code == 304
        assert int(cached.headers["RateLimit-Remaining"]) == REGISTRY.value(READ.limit_key) - 2
        assert "RateLimit-Limit" not in client.get("/healthz").headers


def test_rest_429_uses_the_envelope_with_retry_after() -> None:
    app = create_app(SETTINGS, redis=FakeAsyncRedis(server=FakeServer()))
    clock = FrozenClock(T0)
    source = MemoryConfigSource()
    source.values[READ.limit_key] = 1
    config = ConfigService(REGISTRY, source, clock)
    asyncio.run(config.start())
    app.state.rate_limiter = RateLimiter(FakeAsyncRedis(server=FakeServer()), config, clock)
    with TestClient(app) as client:
        assert client.get("/api/v1/config").status_code == 200
        response = client.get("/api/v1/config", headers={"X-Installation-Id": "same-device"})
        assert response.status_code == 200  # another installation behind the same IP
        response = client.get("/api/v1/config")
    assert response.status_code == 429
    error = response.json()["error"]
    assert error["code"] == "RATE_LIMITED"
    assert error["details"] == {"limit_class": "read", "retry_after_seconds": 61}
    assert error["request_id"] == response.headers["X-Request-Id"]
    assert response.headers["Retry-After"] == "61"
    assert (response.headers["RateLimit-Limit"], response.headers["RateLimit-Remaining"]) == (
        "1",
        "0",
    )


def _connection(headers: list[tuple[bytes, bytes]], user_id: str | None = None) -> HTTPConnection:
    connection = HTTPConnection({"type": "http", "headers": headers, "client": ("203.0.113.7", 1)})
    if user_id is not None:
        connection.state.user_id = user_id
    return connection


def test_subjects_never_carry_the_raw_ip_or_installation() -> None:
    device_a = caller_subject(_connection([(b"x-installation-id", b"device-a")]))
    device_b = caller_subject(_connection([(b"x-installation-id", b"device-b")]))
    assert device_a.startswith("anon:") and len(device_a) == len("anon:") + 64
    assert device_a != device_b  # IP + installation, not the IP alone
    assert all("203.0.113.7" not in s and "device" not in s for s in (device_a, device_b))
    assert caller_subject(_connection([], user_id="0193")) == "user:0193"
    assert Bucket(UPLOAD, "user:0193").redis_key == "rl:ratelimit.upload.per_hour:3600:user:0193"
