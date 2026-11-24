"""Journeys 1 and 2 of spec 30 §30.7 over HTTP, the exit condition of slice 01 (31 §31.6), each
ending with the log scan of TC-SEC-001 (and TC-AUTH-013, its chapter 10 twin).

Only what lies outside the process is faked: PostgreSQL is real, SMS go to the sink of 30 §30.3,
Redis is fakeredis and time is a frozen clock.
"""

import asyncio
import io
import logging
import sys
from collections.abc import AsyncIterator
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from typing import Any
from uuid import uuid4, uuid7

import httpx2
import pytest
from fakeredis import FakeAsyncRedis, FakeServer
from sqlalchemy import text

from app.core.clock import FrozenClock
from app.core.logging import JsonFormatter
from app.core.settings import Settings
from app.main import create_app
from hangmu_test_sinks.app import create_app as create_sink

from .conftest import alembic
from .logscan import leaks
from .test_consents import add_document

T0 = datetime(2026, 11, 18, 2, 0, tzinfo=UTC)  # 09:00 in Viet Nam
INVITE, NAME = "HANGMU-HANH-TRINH", "Lê Văn Hư Cấu"  # fictional
APP = {"X-Platform": "android", "X-App-Version": "1.0.0"}
PHONE_A, PHONE_B = str(uuid4()), str(uuid4())  # installation ids of two phones
AUTH_09 = (("terms", "terms"), ("community_standards", "community_standards"))
AUTH_09 += (("privacy_notice", "privacy"),)


@pytest.fixture
def anyio_backend() -> tuple[str, dict[str, Any]]:
    loop = {"loop_factory": asyncio.SelectorEventLoop} if sys.platform == "win32" else {}
    return ("asyncio", loop)


@pytest.fixture
async def api(fresh_database: str) -> AsyncIterator[SimpleNamespace]:
    alembic(fresh_database, "upgrade", "head")
    sink = httpx2.AsyncClient(
        transport=httpx2.ASGITransport(app=create_sink()), base_url="http://s"
    )
    clock = FrozenClock(T0)
    settings = Settings(
        app_env="ci", database_url=fresh_database, sms_provider="sink", sms_sink_url="http://s"
    )
    app = create_app(settings, redis=FakeAsyncRedis(server=FakeServer()), clock=clock, http=sink)
    await app.state.config.start()
    db = app.state.database
    for doc_type in ("terms", "community_standards", "privacy"):
        await add_document(db, doc_type, (1, 0), T0 - timedelta(days=30))
    async with db.transaction() as session:
        await session.execute(
            text(
                "INSERT INTO beta_invites (id, code_hash, max_uses, created_at)"
                " VALUES (:i, :c, 10, :t)"
            ),
            {"i": uuid7(), "c": app.state.otp.invite_hash(INVITE), "t": T0},
        )
    logs, root = io.StringIO(), logging.getLogger()
    handler = logging.StreamHandler(logs)
    handler.setFormatter(JsonFormatter())
    root.addHandler(handler)
    transport = httpx2.ASGITransport(app=app)
    async with httpx2.AsyncClient(transport=transport, base_url="http://api/api/v1") as client:
        yield SimpleNamespace(client=client, sink=sink, clock=clock, logs=logs, used=[])
    root.removeHandler(handler)
    await sink.aclose()
    await db.dispose()


def headers(phone: str, token: str | None = None) -> dict[str, str]:
    sent = APP | {"X-Installation-Id": phone, "Idempotency-Key": str(uuid4())}
    return sent | ({"Authorization": f"Bearer {token}"} if token else {})


async def sign_in(api: SimpleNamespace, typed: str, phone: str, invite: str | None = INVITE) -> Any:
    """AUTH-02 and AUTH-05 on the phone ``phone``; returns the verify answer."""
    number = "+84" + typed.replace(" ", "")[1:]
    body = {"phone": typed, "installation_id": phone} | ({"invite_code": invite} if invite else {})
    started = await api.client.post("/auth/otp/start", json=body, headers=headers(phone))
    assert started.status_code == 201, started.json()
    code = (await api.sink.get("/test/sms/otp", params={"to": number})).json()["code"]
    device = {"platform": "android", "model": "Pixel", "os_version": "16", "app_version": "1.0.0"}
    challenge = started.json()["challenge_id"]
    body = {"challenge_id": challenge, "code": code, "installation_id": phone, "device": device}
    verified = await api.client.post("/auth/otp/verify", json=body, headers=headers(phone))
    assert verified.status_code == 200, verified.json()
    api.used += [number, code, verified.json()["access_token"], verified.json()["refresh_token"]]
    return verified.json()


async def onboard(api: SimpleNamespace, phone: str, token: str, born: str) -> str:
    """AUTH-08, then AUTH-09 when it comes next; returns the next step."""
    body = {"full_name": NAME, "birth_date": born}
    step = (
        await api.client.post("/me/onboarding/identity", json=body, headers=headers(phone, token))
    ).json()["next_step"]
    if step != "consents":
        return str(step)
    current = (await api.client.get("/legal/documents/current")).json()["data"]
    versions = {document["doc_type"]: document["version"] for document in current}
    for consent, doc_type in AUTH_09:
        body = {"action": "grant", "document_version": versions[doc_type], "surface": "AUTH-09"}
        put = await api.client.put(
            f"/me/consents/{consent}", json=body, headers=headers(phone, token)
        )
        assert put.status_code == 204, put.json()
    return "nickname"


async def refresh(api: SimpleNamespace, token: str) -> Any:
    pair = (
        await api.client.post("/auth/refresh", json={"refresh_token": token}, headers=APP)
    ).json()
    api.used += [pair["access_token"], pair["refresh_token"]]
    return pair


def clean(api: SimpleNamespace) -> bool:
    logged = api.logs.getvalue()
    assert logged, "nothing was logged: the scan would prove nothing"
    return leaks(logged, api.used) == []


@pytest.mark.anyio
async def test_journey_1_a_phone_number_signs_up_to_an_active_account(
    api: SimpleNamespace,
) -> None:
    verified = await sign_in(api, "0912 000 111", PHONE_A)
    assert (verified["next_step"], verified["user"]["status"]) == ("dob", "pending_verification")
    token = verified["access_token"]
    assert await onboard(api, PHONE_A, token, "1996-04-02") == "nickname"
    auth = headers(PHONE_A, token)
    free = await api.client.get(
        "/nicknames/availability", params={"nickname": "Fan.Do"}, headers=auth
    )
    assert free.json() == {"available": True}
    done = await api.client.patch(
        "/me", json={"nickname": "Fan.Do"}, headers=auth | {"If-Match": '"v0"'}
    )
    assert (done.json()["status"], done.json()["next_step"]) == ("active", "none")
    member = await refresh(api, verified["refresh_token"])
    account = await api.client.get("/me/account", headers=headers(PHONE_A, member["access_token"]))
    assert (account.json()["phone_masked"], account.json()["status"]) == (
        "+84 91* *** 111",
        "active",
    )
    assert clean(api)  # TC-SEC-001


@pytest.mark.anyio
async def test_journey_1_someone_under_16_waits_for_a_guardian(api: SimpleNamespace) -> None:
    verified = await sign_in(api, "0912000222", PHONE_A)
    token = verified["access_token"]
    assert await onboard(api, PHONE_A, token, "2011-06-01") == "guardian"  # 15 (AC-AUTH-11)
    auth = headers(PHONE_A, token)
    assert (await api.client.get("/me", headers=auth)).json()["next_step"] == "guardian"
    early = await api.client.patch(
        "/me", json={"nickname": "Be.Do"}, headers=auth | {"If-Match": '"v0"'}
    )
    assert early.json()["error"]["code"] == "STATE_TRANSITION_INVALID"
    assert clean(api)  # TC-SEC-001


@pytest.mark.anyio
async def test_journey_2_two_phones_rotate_tokens_then_sign_out_everywhere(
    api: SimpleNamespace,
) -> None:
    first = await sign_in(api, "0912000333", PHONE_A)
    await onboard(api, PHONE_A, first["access_token"], "1990-01-01")
    nickname = headers(PHONE_A, first["access_token"]) | {"If-Match": '"v0"'}
    await api.client.patch("/me", json={"nickname": "Hai.May"}, headers=nickname)
    on_a = await refresh(api, first["refresh_token"])
    api.clock.advance(timedelta(seconds=61))
    on_b = await sign_in(api, "0912000333", PHONE_B, invite=None)
    assert on_b["next_step"] == "none"
    api.clock.advance(timedelta(minutes=5))
    rotated = await refresh(api, on_a["refresh_token"])
    assert rotated["refresh_token"] != on_a["refresh_token"]
    from_b = headers(PHONE_B, on_b["access_token"])
    assert len((await api.client.get("/me/sessions", headers=from_b)).json()["data"]) == 2
    everywhere = await api.client.delete("/me/sessions", params={"scope": "all"}, headers=from_b)
    assert everywhere.status_code == 204
    for phone, token in ((PHONE_A, rotated["access_token"]), (PHONE_B, on_b["access_token"])):
        assert (await api.client.get("/me", headers=headers(phone, token))).status_code == 401
    body = {"refresh_token": rotated["refresh_token"]}
    stale = await api.client.post("/auth/refresh", json=body, headers=APP)
    assert stale.json()["error"]["code"] == "AUTH_SESSION_REVOKED"
    assert clean(api)  # TC-SEC-001


def test_tc_sec_001_the_scanner_finds_numbers_codes_and_tokens() -> None:
    leaked = (
        'msg="sent 0912345678" token=eyJhbGciOiJFUzI1NiJ9.eyJzdWIiOiJ4In0.c2lnbmF0dXJl code 482913'
    )
    assert len(leaks(leaked, ["482913"])) == 3
    assert leaks('{"msg": "[PHONE] Bearer [TOKEN]", "id": "0192f4a8-482913aa"}', ["482913"]) == []
    # digit runs inside a random id are not phone numbers; a number in a query string is one
    assert leaks('"request_id": "019a4c2e-7b31-7f0e-8d6c-a0912345678b"', []) == []
    assert len(leaks("GET /test/sms/otp?to=%2B84912345678", [])) == 1


async def member(api: SimpleNamespace, typed: str, phone: str, nickname: str) -> str:
    """Journey 1 up to an active adult member; returns an access token with scope ``user``."""
    verified = await sign_in(api, typed, phone)
    await onboard(api, phone, verified["access_token"], "1995-05-05")
    named = headers(phone, verified["access_token"]) | {"If-Match": '"v0"'}
    assert (await api.client.patch("/me", json={"nickname": nickname}, headers=named)).is_success
    return str((await refresh(api, verified["refresh_token"]))["access_token"])


@pytest.mark.anyio
async def test_journey_3_a_text_post_sent_again_with_its_key_is_posted_once(
    api: SimpleNamespace,
) -> None:
    """Journey 3 without images, the exit condition of slice 04 (31 §31.6, AC-COMM-01)."""
    author = await member(api, "0912000444", PHONE_A, "Fan.Viet")
    reader = await member(api, "0912000555", PHONE_B, "Fan.Doc")
    once = headers(PHONE_A, author)  # one Idempotency-Key for every copy, as the app keeps it
    text_post = {"body": "Đội hình hôm nay có nhiều điểm sáng ở hàng tiền vệ."}
    first = await api.client.post("/posts", json=text_post, headers=once)  # the answer is lost
    copies = [await api.client.post("/posts", json=text_post, headers=once)]
    copies += await asyncio.gather(
        *(api.client.post("/posts", json=text_post, headers=once) for _ in range(2))
    )
    post = first.json()
    assert (first.status_code, post["status"]) == (201, "published")
    assert all(c.status_code == 201 and c.json() == post for c in copies)
    assert all(c.headers["Idempotent-Replayed"] == "true" for c in copies)
    seen_by_reader = await api.client.get("/feed", headers=headers(PHONE_B, reader))
    assert [p["id"] for p in seen_by_reader.json()["data"]] == [post["id"]]
    said = headers(PHONE_B, reader)
    url = f"/posts/{post['id']}/comments"
    comments = [await api.client.post(url, json={"body": "Chuẩn!"}, headers=said) for _ in range(2)]
    assert comments[0].json() == comments[1].json() and comments[0].status_code == 201
    target = f"/targets/post/{post['id']}/reaction"
    for _ in range(2):
        liked = await api.client.put(target, json={}, headers=headers(PHONE_B, reader))
        assert liked.json() == {"liked": True, "reaction_count": 1}
    final = await api.client.get(f"/posts/{post['id']}", headers=headers(PHONE_A, author))
    assert (final.json()["comment_count"], final.json()["reaction_count"]) == (1, 1)
    assert final.headers["ETag"] == '"v1"'
    assert clean(api)  # TC-SEC-001
