"""Idempotency-Key handling (spec 03 §3.2.2, P-F F.4 HM-API-212, AC-API-11).

A command first claims its key in a short transaction, so a concurrent duplicate is answered with
409 IDEMPOTENCY_IN_PROGRESS. The response is then stored in the same transaction as the business
change: a committed change always has its stored response. Errors caused by the request (400, 404,
422) are stored; 401, 403, 409, 412, 429 and 5xx are not, so a retry is evaluated again.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any
from uuid import UUID

from fastapi import Request
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from .clock import Clock
from .db import Database
from .errors import AppError, CoreError, envelope
from .request_context import request_id_var

STORED_ERROR_STATUSES = frozenset({400, 404, 422})
REPLAY_HEADER = "Idempotent-Replayed"


def request_fingerprint(method: str, route: str, path_params: dict[str, Any], body: bytes) -> bytes:
    """SHA-256 of method, route template, path parameters and the canonical JSON body."""
    try:
        canonical = json.dumps(
            json.loads(body), sort_keys=True, separators=(",", ":"), ensure_ascii=False
        ).encode()
    except ValueError:
        canonical = body
    head = json.dumps([method.upper(), route, sorted((k, str(v)) for k, v in path_params.items())])
    return hashlib.sha256(head.encode() + b"\n" + canonical).digest()


@dataclass(frozen=True, slots=True)
class IdempotencyKey:
    scope: str  # "user:{id}" or "device:{installation_id}"
    route: str  # "POST /api/v1/posts"
    key: UUID
    fingerprint: bytes


async def idempotency_key(request: Request) -> IdempotencyKey:
    """FastAPI dependency for commands that require ``Idempotency-Key``."""
    raw = request.headers.get("Idempotency-Key")
    if not raw:
        raise AppError(CoreError.IDEMPOTENCY_KEY_REQUIRED, "Idempotency-Key header is required")
    try:
        key = UUID(raw)
    except ValueError:
        raise AppError(CoreError.BAD_REQUEST, "Idempotency-Key must be a UUID") from None
    user_id = getattr(request.state, "user_id", None)  # set by authentication (slice 01)
    if user_id is not None:
        scope = f"user:{user_id}"
    else:
        try:  # unauthenticated commands are scoped to the installation (P-F F.4, ASM-390)
            scope = f"device:{UUID(request.headers.get('X-Installation-Id', ''))}"
        except ValueError:
            raise AppError(CoreError.BAD_REQUEST, "X-Installation-Id must be a UUID") from None
    route = request.scope.get("route")
    template = str(getattr(route, "path", request.url.path))
    body = await request.body()
    fingerprint = request_fingerprint(request.method, template, request.path_params, body)
    return IdempotencyKey(scope, f"{request.method} {template}", key, fingerprint)


Work = Callable[[AsyncSession], Awaitable[Any]]

_CLAIM = text(
    "INSERT INTO idempotency_keys (scope_key, route, key, request_hash, status, created_at,"
    " expires_at) VALUES (:scope, :route, :key, :hash, 'in_progress', :now, :expires)"
    " ON CONFLICT DO NOTHING RETURNING created_at"
)
_LOCK = text(
    "SELECT request_hash, status, response_status, response_body, created_at, expires_at"
    " FROM idempotency_keys WHERE scope_key = :scope AND route = :route AND key = :key"
    " FOR UPDATE"
)
_TAKE_OVER = text(
    "UPDATE idempotency_keys SET request_hash = :hash, status = 'in_progress',"
    " response_status = NULL, response_body = NULL, created_at = :now, expires_at = :expires"
    " WHERE scope_key = :scope AND route = :route AND key = :key"
)
_FINISH = text(
    "UPDATE idempotency_keys SET status = 'completed', response_status = :status,"
    " response_body = CAST(:body AS jsonb)"
    " WHERE scope_key = :scope AND route = :route AND key = :key"
    " AND status = 'in_progress' AND created_at = :claimed"
)
_RELEASE = text(
    "DELETE FROM idempotency_keys"
    " WHERE scope_key = :scope AND route = :route AND key = :key"
    " AND status = 'in_progress' AND created_at = :claimed"
)


class IdempotencyStore:
    def __init__(self, db: Database, clock: Clock, ttl: timedelta, in_progress_timeout: timedelta):
        self._db = db
        self._clock = clock
        self._ttl = ttl
        self._timeout = in_progress_timeout

    async def execute(self, ident: IdempotencyKey, status_code: int, work: Work) -> JSONResponse:
        claimed = await self._claim(ident)
        if isinstance(claimed, JSONResponse):
            return claimed
        try:
            async with self._db.transaction() as session:
                body = jsonable_encoder(await work(session))
                await self._finish(session, ident, claimed, status_code, body)
        except AppError as exc:
            if int(exc.status) in STORED_ERROR_STATUSES:
                stored = envelope(exc.code, exc.message, request_id_var.get(), exc.details)
                async with self._db.transaction() as session:
                    await self._finish(session, ident, claimed, int(exc.status), stored)
            else:
                await self._release(ident, claimed)
            raise
        except BaseException:
            await self._release(ident, claimed)
            raise
        return JSONResponse(body, status_code=status_code)

    def _params(self, ident: IdempotencyKey) -> dict[str, Any]:
        return {"scope": ident.scope, "route": ident.route, "key": ident.key}

    async def _claim(self, ident: IdempotencyKey) -> datetime | JSONResponse:
        now = self._clock.now()
        params = {
            **self._params(ident),
            "hash": ident.fingerprint,
            "now": now,
            "expires": now + self._ttl,
        }
        async with self._db.transaction() as session:
            inserted = await session.execute(_CLAIM, params)
            if inserted.first() is not None:
                return now
            row = (await session.execute(_LOCK, params)).one()
            if row.expires_at <= now:
                await session.execute(_TAKE_OVER, params)
                return now
            if bytes(row.request_hash) != ident.fingerprint:
                raise AppError(CoreError.IDEMPOTENCY_KEY_REUSED, "key reused with another request")
            if row.status == "completed":
                return JSONResponse(
                    row.response_body,
                    status_code=row.response_status,
                    headers={REPLAY_HEADER: "true"},
                )
            if row.created_at + self._timeout > now:
                raise AppError(
                    CoreError.IDEMPOTENCY_IN_PROGRESS,
                    "request in progress",
                    headers={"Retry-After": "1"},
                )
            await session.execute(_TAKE_OVER, params)  # the earlier attempt timed out
            return now

    async def _finish(
        self,
        session: AsyncSession,
        ident: IdempotencyKey,
        claimed: datetime,
        status_code: int,
        body: Any,
    ) -> None:
        result = await session.execute(
            _FINISH,
            {
                **self._params(ident),
                "status": status_code,
                "body": json.dumps(body),
                "claimed": claimed,
            },
        )
        if getattr(result, "rowcount", 0) != 1:  # another request took the key over
            raise AppError(
                CoreError.IDEMPOTENCY_IN_PROGRESS, "key taken over", headers={"Retry-After": "1"}
            )

    async def _release(self, ident: IdempotencyKey, claimed: datetime) -> None:
        async with self._db.transaction() as session:
            await session.execute(
                _RELEASE,
                {**self._params(ident), "claimed": claimed},
            )


def store_of(request: Request) -> IdempotencyStore:
    """Dependency for command handlers (spec 03 §3.2.2); needs the database."""
    store: IdempotencyStore | None = getattr(request.app.state, "idempotency", None)
    if store is None:
        raise AppError(CoreError.SERVICE_UNAVAILABLE, "commands need a database")
    return store
