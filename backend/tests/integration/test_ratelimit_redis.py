"""The rate limit script on a real Redis (spec 03 §3.2.3, §3.9 Redis 7.2): Lua 5.1 arithmetic, key
expiry and removal of slices that left the window."""

from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import uuid4

import pytest
from redis.asyncio import Redis

from app.core.clock import FrozenClock
from app.core.config import ConfigService, MemoryConfigSource, Registry
from app.core.errors import AppError
from app.core.ratelimit import CALLER_RULES, Bucket, LimitClass, RateLimiter
from app.core.settings import Settings

REGISTRY = Registry.load(Settings(app_env="ci").config_dir, "ci")
READ = CALLER_RULES[LimitClass.READ]


@pytest.fixture
def anyio_backend() -> tuple[str, dict[str, Any]]:
    return ("asyncio", {})


@pytest.mark.anyio
async def test_sliding_window_on_redis(redis_url: str) -> None:
    clock = FrozenClock(datetime(2026, 11, 12, 11, 0, 0, 250_000, tzinfo=UTC))
    source = MemoryConfigSource()
    source.values[READ.limit_key] = 2
    config = ConfigService(REGISTRY, source, clock)
    await config.start()
    redis = Redis.from_url(redis_url)
    limiter = RateLimiter(redis, config, clock)
    bucket = Bucket(READ, f"test:{uuid4()}")
    try:
        for remaining in (1, 0):
            decision = await limiter.check(LimitClass.READ, [bucket])
            assert decision is not None
            assert decision.remaining == remaining
        with pytest.raises(AppError) as denied:
            await limiter.check(LimitClass.READ, [bucket])
        assert denied.value.details == {"limit_class": "read", "retry_after_seconds": 61}
        assert 0 < await redis.pttl(bucket.redis_key) <= 61_000
        clock.advance(timedelta(seconds=60, milliseconds=750))  # first slice no longer overlaps
        decision = await limiter.check(LimitClass.READ, [bucket])
        assert decision is not None
        assert decision.remaining == 1
        assert await redis.hlen(bucket.redis_key) == 1  # the old slice was removed
    finally:
        await redis.delete(bucket.redis_key)
        await redis.aclose()
