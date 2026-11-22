"""Idempotency-Key handling (spec 03 §3.2.2, P-F F.4 HM-API-212, AC-API-11, AC-COMM-01).

Two modes, as F.4 separates them:
- ``execute``: the command claims its key in a short transaction first, so a concurrent duplicate is
  answered with 409 IDEMPOTENCY_IN_PROGRESS; meant for commands that call outside services.
- ``execute_atomic``: for commands that write only this database (posts, comments; DEC-065 item 13)
  the key is claimed inside the business transaction itself. A concurrent duplicate waits on the
  key's unique index, then replays the stored answer: every copy gets the same resource.
Either way the response is stored in the same transaction as the business change, so a committed
change always has its stored response. Errors caused by the request (400, 404, 422) are stored;
401, 403, 409, 412, 429 and 5xx are not, so a retry is evaluated again.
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
from fastapi.responses import JSONResponse
from pydantic_core import to_jsonable_python
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from .clock import Clock
from .concurrency import etag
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
                body = to_jsonable_python(await work(session))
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

    async def execute_atomic(
        self, ident: IdempotencyKey, status_code: int, work: Work, *, with_etag: bool = False
    ) -> JSONResponse:
        """Claim, work and store in one transaction; ``with_etag`` adds ``ETag: "v{version}"``
        from the body to the 2xx answer and to its replays (HM-API-213)."""
        params = self._claim_params(ident)
        failure: AppError | None = None
        async with self._db.transaction() as session:
            replay = await self._take(session, ident, params)
            if replay is not None:
                return _answer(replay[1], replay[0], with_etag, replayed=True)
            try:
                async with session.begin_nested():  # a refused request leaves only its answer
                    body, status = to_jsonable_python(await work(session)), status_code
            except AppError as exc:
                if int(exc.status) not in STORED_ERROR_STATUSES:
                    raise  # the key goes with the rolled-back transaction: a retry runs again
                failure, status = exc, int(exc.status)
                body = envelope(exc.code, exc.message, request_id_var.get(), exc.details)
            await self._finish(session, ident, params["now"], status, body)
        if failure is not None:
            raise failure
        return _answer(body, status, with_etag, replayed=False)

    def _params(self, ident: IdempotencyKey) -> dict[str, Any]:
        return {"scope": ident.scope, "route": ident.route, "key": ident.key}

    def _claim_params(self, ident: IdempotencyKey) -> dict[str, Any]:
        now = self._clock.now()
        return {
            **self._params(ident),
            "hash": ident.fingerprint,
            "now": now,
            "expires": now + self._ttl,
        }

    async def _claim(self, ident: IdempotencyKey) -> datetime | JSONResponse:
        params = self._claim_params(ident)
        async with self._db.transaction() as session:
            replay = await self._take(session, ident, params)
        if replay is not None:
            return _answer(replay[1], replay[0], False, replayed=True)
        claimed: datetime = params["now"]
        return claimed

    async def _take(
        self, session: AsyncSession, ident: IdempotencyKey, params: dict[str, Any]
    ) -> tuple[int, Any] | None:
        """Take the key in ``session``: None when this request runs, else the stored answer.

        A duplicate whose first copy has not committed yet waits on the unique index here.
        """
        inserted = await session.execute(_CLAIM, params)
        if inserted.first() is not None:
            return None
        row = (await session.execute(_LOCK, params)).one()
        now = params["now"]
        if row.expires_at <= now:
            await session.execute(_TAKE_OVER, params)
            return None
        if bytes(row.request_hash) != ident.fingerprint:
            raise AppError(CoreError.IDEMPOTENCY_KEY_REUSED, "key reused with another request")
        if row.status == "completed":
            return int(row.response_status), row.response_body
        if row.created_at + self._timeout > now:
            raise AppError(
                CoreError.IDEMPOTENCY_IN_PROGRESS,
                "request in progress",
                headers={"Retry-After": "1"},
            )
        await session.execute(_TAKE_OVER, params)  # the earlier attempt timed out
        return None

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


def _answer(body: Any, status: int, with_etag: bool, *, replayed: bool) -> JSONResponse:
    headers = {REPLAY_HEADER: "true"} if replayed else {}
    if with_etag and status < 300 and isinstance(body, dict) and "version" in body:
        headers["ETag"] = etag(int(body["version"]))
    return JSONResponse(body, status_code=status, headers=headers)


def store_of(request: Request) -> IdempotencyStore:
    """Dependency for command handlers (spec 03 §3.2.2); needs the database."""
    store: IdempotencyStore | None = getattr(request.app.state, "idempotency", None)
    if store is None:
        raise AppError(CoreError.SERVICE_UNAVAILABLE, "commands need a database")
    return store
