"""Cursor pagination (spec 03 §3.2, P-F F.1 HM-API-205, F.2 HM-API-209).

A cursor is ``base64url(payload).base64url(HMAC-SHA256)``; the payload holds the version, key id,
sort keys, a hash of the filters, a hash of the caller and the expiry. Any mismatch answers
400 CURSOR_INVALID. Old keys stay valid until their cursors expire, so keys can rotate.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import timedelta
from typing import Any

from .clock import Clock
from .errors import AppError, CoreError

VERSION = 1


def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def _unb64(text: str) -> bytes:
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


def _digest(value: Any) -> str:
    raw = json.dumps(value, sort_keys=True, separators=(",", ":"), default=str).encode()
    return _b64(hashlib.sha256(raw).digest()[:16])


def parse_signing_keys(spec: str) -> dict[str, bytes]:
    """``"kid1:base64,kid0:base64"`` → keys; the first one signs new cursors."""
    keys: dict[str, bytes] = {}
    for part in filter(None, (p.strip() for p in spec.split(","))):
        kid, _, secret = part.partition(":")
        if not kid or not secret:
            raise ValueError("cursor keys must read 'kid:base64secret'")
        keys[kid] = _unb64(secret)
    if not keys:
        raise ValueError("at least one cursor key is required")
    return keys


class CursorCodec:
    def __init__(self, keys: Mapping[str, bytes], clock: Clock, ttl: timedelta) -> None:
        self._keys = dict(keys)
        self._kid = next(iter(self._keys))
        self._clock = clock
        self._ttl = ttl

    def encode(
        self, sort_keys: Sequence[Any], *, filters: Mapping[str, Any], subject: str | None
    ) -> str:
        payload = {
            "v": VERSION,
            "kid": self._kid,
            "k": list(sort_keys),
            "f": _digest(filters),
            "s": _digest(subject),
            "exp": int((self._clock.now() + self._ttl).timestamp()),
        }
        body = _b64(json.dumps(payload, separators=(",", ":"), default=str).encode())
        return f"{body}.{self._sign(self._kid, body)}"

    def decode(self, cursor: str, *, filters: Mapping[str, Any], subject: str | None) -> list[Any]:
        try:
            body, signature = cursor.split(".")
            payload = json.loads(_unb64(body))
            kid = str(payload["kid"])
            valid = (
                kid in self._keys
                and hmac.compare_digest(signature, self._sign(kid, body))
                and payload["v"] == VERSION
                and payload["f"] == _digest(filters)
                and payload["s"] == _digest(subject)
                and payload["exp"] > self._clock.now().timestamp()
            )
        except ValueError, KeyError, TypeError:
            valid = False
        if not valid:
            raise AppError(CoreError.CURSOR_INVALID, "cursor is invalid or expired")
        return list(payload["k"])

    def _sign(self, kid: str, body: str) -> str:
        return _b64(hmac.new(self._keys[kid], body.encode(), hashlib.sha256).digest())


def page_limit(requested: int | None, default: int, maximum: int) -> int:
    """Default when absent; above the maximum it is cut, not refused (HM-API-205)."""
    if requested is None or requested < 1:
        return default
    return min(requested, maximum)


@dataclass(frozen=True, slots=True)
class Page:
    data: list[Any]
    next_cursor: str | None

    def as_json(self) -> dict[str, Any]:
        return {
            "data": self.data,
            "next_cursor": self.next_cursor,
            "has_more": self.next_cursor is not None,
        }
