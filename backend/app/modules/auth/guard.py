"""Who is calling: bearer token, live session, scope (spec 03 §3.3, 10 HM-AUTH-013, 203; DEC-045).

The access token is verified first (``AUTH_TOKEN_EXPIRED``, ``AUTH_REQUIRED``). Its session must
still be active: the answer is cached ``auth.revocation.max_propagation_seconds`` per session
(Redis ``sess:{sid}``, or the database alone when Redis is absent), so a revocation takes effect
within that time (AC-AUTH-03, DEC-045). Routes then name the scopes they accept; any other scope
gets ``403 SCOPE_INSUFFICIENT`` (10.3 mục 6, TC-AUTH-006). The caller's id is put on
``request.state.user_id`` for rate limits and idempotency scopes.
"""

from __future__ import annotations

import contextlib
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any

from fastapi import Request
from redis.asyncio import Redis
from redis.exceptions import RedisError
from sqlalchemy import text

from app.core.errors import AppError, CoreError

from .otp import AuthDeps
from .tokens import AccessClaims, TokenSigner

_ACTIVE = text(
    "SELECT revoked_at IS NULL AND absolute_expires_at > :now FROM sessions WHERE id = :id"
)


@dataclass(frozen=True, slots=True)
class Caller:
    claims: AccessClaims

    @property
    def user_id(self) -> Any:
        return self.claims.user_id

    @property
    def session_id(self) -> Any:
        return self.claims.session_id


class Guard:
    def __init__(self, deps: AuthDeps, tokens: TokenSigner, redis: Redis | None) -> None:
        self._deps, self._tokens, self._redis = deps, tokens, redis

    async def identify(self, request: Request) -> None:
        """Before the rate limit: name the user of a valid token; never fails the request."""
        with contextlib.suppress(AppError):
            request.state.user_id = self._claims(request).user_id

    async def caller(self, request: Request) -> Caller:
        claims = self._claims(request)
        if not await self._session_active(claims):
            raise AppError(CoreError.AUTH_SESSION_REVOKED, "session is no longer active")
        request.state.user_id = claims.user_id
        return Caller(claims)

    def _claims(self, request: Request) -> AccessClaims:
        cached: AccessClaims | None = getattr(request.state, "access_claims", None)
        if cached is not None:
            return cached
        scheme, _, token = request.headers.get("authorization", "").partition(" ")
        if scheme.lower() != "bearer" or not token:
            raise AppError(CoreError.AUTH_REQUIRED, "bearer token required")
        claims = self._tokens.verify(token.strip())
        request.state.access_claims = claims
        return claims

    async def _session_active(self, claims: AccessClaims) -> bool:
        key = f"sess:{claims.session_id}"
        cached = await self._cache_get(key)
        if cached is not None:
            return cached == b"1"
        async with self._deps.db.transaction() as session:
            params = {"id": claims.session_id, "now": self._deps.clock.now()}
            active = bool((await session.execute(_ACTIVE, params)).scalar())
        ttl = int(self._deps.config.value("auth.revocation.max_propagation_seconds"))
        await self._cache_set(key, b"1" if active else b"0", ttl)
        return active

    async def forget(self, session_ids: list[Any]) -> None:
        """Drop cached answers right after a revocation (the TTL is the upper bound)."""
        if self._redis is not None and session_ids:
            # if Redis is down the cache expires within auth.revocation.max_propagation_seconds
            with contextlib.suppress(RedisError):
                await self._redis.delete(*(f"sess:{sid}" for sid in session_ids))

    async def _cache_get(self, key: str) -> bytes | None:
        if self._redis is None:
            return None
        try:
            value = await self._redis.get(key)
        except RedisError:
            return None
        return value.encode() if isinstance(value, str) else value

    async def _cache_set(self, key: str, value: bytes, ttl: int) -> None:
        if self._redis is not None:
            with contextlib.suppress(RedisError):
                await self._redis.set(key, value, ex=ttl)


def scoped(*scopes: str) -> Callable[[Request], Awaitable[Caller]]:
    """Route dependency: ``caller: Annotated[Caller, Depends(scoped("user"))]``."""

    async def dependency(request: Request) -> Caller:
        guard: Guard | None = request.app.state.guard
        if guard is None:
            raise AppError(CoreError.SERVICE_UNAVAILABLE, "accounts need a database")
        caller = await guard.caller(request)
        if caller.claims.scope not in scopes:
            raise AppError(CoreError.SCOPE_INSUFFICIENT, "token scope does not allow this call")
        return caller

    return dependency
