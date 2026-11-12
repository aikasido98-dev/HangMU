import base64
import os
from datetime import UTC, datetime, timedelta
from typing import Annotated

import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient
from pydantic import SecretStr

from app.core.clock import FrozenClock
from app.core.concurrency import etag, if_match_version
from app.core.config import Registry
from app.core.errors import AppError
from app.core.http_errors import install_error_handlers
from app.core.pagination import CursorCodec, Page, page_limit, parse_signing_keys
from app.core.settings import Settings
from app.main import create_app

REGISTRY = Registry.load(Settings(app_env="ci").config_dir, "ci")
TTL = timedelta(hours=REGISTRY.value("api.cursor.ttl_hours"))
FILTERS = {"author_id": "u1"}


def codec(clock: FrozenClock, **keys: bytes) -> CursorCodec:
    return CursorCodec(keys or {"k1": b"a" * 32}, clock, TTL)


def assert_invalid(
    decoder: CursorCodec, cursor: str, subject: str = "user-1", filters: dict[str, str] = FILTERS
) -> None:
    with pytest.raises(AppError) as caught:
        decoder.decode(cursor, filters=filters, subject=subject)
    assert caught.value.code == "CURSOR_INVALID"


def test_cursor_round_trip_and_tc_api_003_tampering() -> None:
    clock = FrozenClock(datetime(2026, 11, 12, 12, tzinfo=UTC))
    c = codec(clock)
    cursor = c.encode(["2026-11-12T11:00:00.000Z", "0193"], filters=FILTERS, subject="user-1")
    assert c.decode(cursor, filters=FILTERS, subject="user-1") == [
        "2026-11-12T11:00:00.000Z",
        "0193",
    ]
    for position in (3, len(cursor) - 3):  # one byte changed in the payload or the signature
        tampered = (
            cursor[:position] + ("A" if cursor[position] != "A" else "B") + cursor[position + 1 :]
        )
        assert_invalid(c, tampered)


def test_cursor_is_bound_to_caller_filters_and_ttl() -> None:
    clock = FrozenClock(datetime(2026, 11, 12, 12, tzinfo=UTC))
    c = codec(clock)
    cursor = c.encode([1], filters=FILTERS, subject="user-1")
    assert_invalid(c, cursor, subject="user-2")
    assert_invalid(c, cursor, filters={"author_id": "u2"})
    assert_invalid(c, "garbage")
    clock.advance(TTL + timedelta(seconds=1))
    assert_invalid(c, cursor)


def test_rotated_keys_still_read_old_cursors() -> None:
    clock = FrozenClock(datetime(2026, 11, 12, 12, tzinfo=UTC))
    old = codec(clock, k1=b"a" * 32).encode([1], filters=FILTERS, subject=None)
    rotated = codec(clock, k2=b"b" * 32, k1=b"a" * 32)
    assert rotated.decode(old, filters=FILTERS, subject=None) == [1]
    assert_invalid(codec(clock, k2=b"b" * 32), old, subject=None)  # k1 retired


def test_signing_keys_and_page_limits() -> None:
    secret = base64.urlsafe_b64encode(os.urandom(32)).decode().rstrip("=")
    assert list(parse_signing_keys(f"new:{secret}, old:{secret}")) == ["new", "old"]
    with pytest.raises(ValueError, match="kid:base64secret"):
        parse_signing_keys("missing-colon")
    default, maximum = REGISTRY.value("api.page.default_limit"), REGISTRY.value("api.page.max_size")
    assert [page_limit(n, default, maximum) for n in (None, 0, 5, 1000)] == [
        default,
        default,
        5,
        maximum,
    ]
    assert Page([1], None).as_json() == {"data": [1], "next_cursor": None, "has_more": False}


def test_production_refuses_to_start_without_cursor_keys() -> None:
    redis = SecretStr("redis://redis.invalid:6379/0")  # the client connects lazily
    with pytest.raises(RuntimeError, match="CURSOR_KEYS"):
        create_app(Settings(app_env="production", redis_url=redis))
    secret = base64.urlsafe_b64encode(os.urandom(32)).decode()
    keys = SecretStr(f"k:{secret}")
    assert create_app(Settings(app_env="production", cursor_keys=keys, redis_url=redis))


def test_if_match_header_rules() -> None:
    app = FastAPI()
    install_error_handlers(app)

    @app.patch("/thing")
    async def patch(version: Annotated[int, Depends(if_match_version)]) -> dict[str, int]:
        return {"version": version}

    client = TestClient(app)
    assert client.patch("/thing").json()["error"]["code"] == "PRECONDITION_REQUIRED"
    assert client.patch("/thing", headers={"If-Match": "*"}).status_code == 412
    assert client.patch("/thing", headers={"If-Match": etag(7)}).json() == {"version": 7}
