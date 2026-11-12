"""Rate limits counted in Redis, shared by REST and WebSocket (spec 03 §3.2.3, P-F HM-API-214).

Counting: a sliding window cut into at most 60 slices (1 s slices for windows up to a minute). Every
slice that overlaps the last ``window`` counts, so no window of that length ever lets more than
``limit`` requests through; a caller is at most one slice late in getting quota back. One Lua script
checks all buckets of a request and records the hit only when every bucket allows it.

Subjects: the user, or before login SHA-256 of IP + ``X-Installation-Id`` (never the IP alone).
Raw identifiers never reach Redis keys, as P-G does for OTP keys.

Redis down (P-N1 §N.2): ``auth`` and ``otp`` fail closed with 503; other classes let the request
through, so reads keep working (ASM-391).
"""

from __future__ import annotations

import logging
import math
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import StrEnum
from typing import Any

from redis.asyncio import Redis
from redis.exceptions import RedisError

from .clock import Clock
from .config import ConfigService
from .errors import AppError, CoreError

_log = logging.getLogger("hangmu.ratelimit")

BREAKER = timedelta(seconds=5)  # skip Redis this long after an error, so requests do not stall


class LimitClass(StrEnum):
    """``details.limit_class`` of a 429; names of the spec 03 §3.2.3 table (ASM-391)."""

    AUTH = "auth"
    OTP = "otp"
    WRITE = "write"
    SOC = "soc"
    CHAT = "chat"
    READ = "read"
    SEARCH = "search"
    AI = "ai"
    UPLOAD = "upload"
    REP = "rep"
    ADMIN = "admin"
    PROFILE_VIEW = "profile_view"


FAIL_CLOSED = frozenset({LimitClass.AUTH, LimitClass.OTP})  # P-N1 §N.2: OTP, login fail-closed


@dataclass(frozen=True, slots=True)
class Rule:
    """``limit_key`` (read from the config at every hit, so ADM-08 changes apply) per ``window``."""

    limit_key: str
    window: timedelta

    def __post_init__(self) -> None:
        seconds = self.window.total_seconds()
        if seconds < 1 or seconds != int(seconds) or (seconds > 60 and seconds % 60):
            raise ValueError(f"{self.limit_key}: window must be 1–60 s or whole minutes")

    @property
    def window_ms(self) -> int:
        return int(self.window.total_seconds()) * 1000

    @property
    def slice_ms(self) -> int:
        return max(1000, self.window_ms // 60)


# Classes counted per caller with one rule. auth, otp, chat, ai and profile_view need more than the
# caller (identifier, account age, quota), so their modules build the buckets and call the limiter.
CALLER_RULES: dict[LimitClass, Rule] = {
    LimitClass.WRITE: Rule("ratelimit.ugc_write.per_minute", timedelta(minutes=1)),
    LimitClass.SOC: Rule("ratelimit.social_toggle.per_minute", timedelta(minutes=1)),
    LimitClass.READ: Rule("ratelimit.read.per_minute", timedelta(minutes=1)),
    LimitClass.SEARCH: Rule("ratelimit.search.per_minute", timedelta(minutes=1)),
    LimitClass.UPLOAD: Rule("ratelimit.upload.per_hour", timedelta(hours=1)),
    LimitClass.REP: Rule("ratelimit.report.per_hour", timedelta(hours=1)),
    LimitClass.ADMIN: Rule("ratelimit.admin.per_minute", timedelta(minutes=1)),
}


@dataclass(frozen=True, slots=True)
class Bucket:
    rule: Rule
    subject: str  # "user:<id>", "anon:<sha256>", … — never a raw phone number or IP

    @property
    def redis_key(self) -> str:
        return f"rl:{self.rule.limit_key}:{self.rule.window_ms // 1000}:{self.subject}"


@dataclass(frozen=True, slots=True)
class Decision:
    """Outcome of a hit, reported for the most constrained bucket."""

    limit_class: LimitClass
    allowed: bool
    limit: int
    remaining: int
    reset_seconds: int  # until the oldest counted request leaves the window
    retry_after_seconds: int = 0

    def headers(self) -> dict[str, str]:
        headers = {
            "RateLimit-Limit": str(self.limit),
            "RateLimit-Remaining": str(self.remaining),
            "RateLimit-Reset": str(self.reset_seconds),
        }
        if not self.allowed:
            headers["Retry-After"] = str(self.retry_after_seconds)
        return headers

    def error(self) -> AppError:
        return AppError(
            CoreError.RATE_LIMITED,
            f"{self.limit_class} rate limit reached",
            details={
                "limit_class": self.limit_class.value,
                "retry_after_seconds": self.retry_after_seconds,
            },
            headers=self.headers(),
        )


# KEYS[k]: hash slice index -> count of bucket k. ARGV: now_ms, cost, then window_ms, slice_ms,
# limit per bucket. Returns {allowed, then used, reset_ms, retry_ms per bucket}.
_SCRIPT = """
local unpack = unpack or table.unpack
local now = tonumber(ARGV[1])
local cost = tonumber(ARGV[2])
local allowed = 1
local state = {}
for k = 1, #KEYS do
  local window = tonumber(ARGV[3 * k])
  local size = tonumber(ARGV[3 * k + 1])
  local limit = tonumber(ARGV[3 * k + 2])
  local first = math.floor((now - window) / size)
  local flat = redis.call('HGETALL', KEYS[k])
  local live, stale, used = {}, {}, 0
  for i = 1, #flat, 2 do
    local index = tonumber(flat[i])
    if index < first then
      stale[#stale + 1] = flat[i]
    else
      local count = tonumber(flat[i + 1])
      live[#live + 1] = {index, count}
      used = used + count
    end
  end
  if #stale > 0 then redis.call('HDEL', KEYS[k], unpack(stale)) end
  table.sort(live, function(a, b) return a[1] < b[1] end)
  local retry = 0
  if used + cost > limit then
    allowed = 0
    retry = window
    local freed = 0
    for _, slice in ipairs(live) do
      freed = freed + slice[2]
      if used - freed + cost <= limit then
        retry = (slice[1] + 1) * size + window - now
        break
      end
    end
  end
  state[k] = {window, size, used, live, retry}
end
local out = {allowed}
for k = 1, #KEYS do
  local window, size, used, live, retry = unpack(state[k])
  local current = math.floor(now / size)
  local oldest = current
  if #live > 0 then oldest = live[1][1] end
  if allowed == 1 then
    redis.call('HINCRBY', KEYS[k], string.format('%d', current), cost)
    redis.call('PEXPIRE', KEYS[k], (current + 1) * size + window - now)
    used = used + cost
  end
  out[#out + 1] = used
  out[#out + 1] = (oldest + 1) * size + window - now
  out[#out + 1] = retry
end
return out
"""


def _seconds(ms: int) -> int:
    return max(1, math.ceil(ms / 1000))


class RateLimiter:
    def __init__(self, redis: Redis, config: ConfigService, clock: Clock) -> None:
        self._script = redis.register_script(_SCRIPT)
        self._config = config
        self._clock = clock
        self._down_until: datetime | None = None

    async def hit(
        self, limit_class: LimitClass, buckets: Sequence[Bucket], *, cost: int = 1
    ) -> Decision | None:
        """Count one request in every bucket; ``None`` while Redis is unavailable."""
        now = self._clock.now()
        if self._down_until is not None and now < self._down_until:
            return None
        limits = [int(self._config.value(b.rule.limit_key)) for b in buckets]
        args: list[int] = [int(now.timestamp() * 1000), cost]
        for bucket, limit in zip(buckets, limits, strict=True):
            args += [bucket.rule.window_ms, bucket.rule.slice_ms, limit]
        try:
            raw: list[Any] = await self._script(keys=[b.redis_key for b in buckets], args=args)
        except RedisError as exc:
            self._down_until = now + BREAKER
            _log.error("rate limiter unavailable: %s", type(exc).__name__)
            return None
        self._down_until = None
        counted = [
            (limit, int(raw[1 + 3 * i]), int(raw[2 + 3 * i]), int(raw[3 + 3 * i]))
            for i, limit in enumerate(limits)
        ]
        if raw[0] == 1:
            limit, used, reset_ms, _ = min(counted, key=lambda c: (c[0] - c[1], -c[2]))
            return Decision(limit_class, True, limit, max(0, limit - used), _seconds(reset_ms))
        limit, used, reset_ms, retry_ms = max(counted, key=lambda c: c[3])
        return Decision(
            limit_class, False, limit, max(0, limit - used), _seconds(reset_ms), _seconds(retry_ms)
        )

    async def check(
        self, limit_class: LimitClass, buckets: Sequence[Bucket], *, cost: int = 1
    ) -> Decision | None:
        """``hit`` that raises 429 ``RATE_LIMITED`` when a bucket is full, and 503 while Redis is
        unavailable for the fail-closed classes."""
        decision = await self.hit(limit_class, buckets, cost=cost)
        if decision is None:
            if limit_class in FAIL_CLOSED:
                raise AppError(
                    CoreError.SERVICE_UNAVAILABLE,
                    "rate limiter unavailable",
                    headers={"Retry-After": str(int(BREAKER.total_seconds()))},
                )
            return None
        if not decision.allowed:
            raise decision.error()
        return decision
