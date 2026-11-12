"""Idempotency-Key handling (spec 03 §3.2.2, P-F F.4 HM-API-212, AC-API-11).

This module first provides the request side (key, scope, fingerprint); the store follows.

A command first claims its key in a short transaction, so a concurrent duplicate is answered with
409 IDEMPOTENCY_IN_PROGRESS. The response is then stored in the same transaction as the business
change: a committed change always has its stored response. Errors caused by the request (400, 404,
422) are stored; 401, 403, 409, 412, 429 and 5xx are not, so a retry is evaluated again.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Any
from uuid import UUID

from fastapi import Request

from .errors import AppError, CoreError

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
