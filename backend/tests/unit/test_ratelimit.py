"""Rate limits (spec 03 §3.2.3, P-F HM-API-214, P-N1 §N.2) on fakeredis, which runs the script in
Lua 5.1 like Redis."""

import asyncio
from collections.abc import Awaitable, Callable
from datetime import UTC, datetime, timedelta

import pytest
from fakeredis import FakeAsyncRedis, FakeServer

from app.core.clock import FrozenClock
from app.core.config import ConfigService, MemoryConfigSource, Registry
from app.core.errors import AppError, CoreError
from app.core.ratelimit import BREAKER, CALLER_RULES, Bucket, LimitClass, RateLimiter, Rule
from app.core.settings import Settings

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
