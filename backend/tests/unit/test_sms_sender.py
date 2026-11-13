"""SmsSender against the SMS sink in process (spec 10 HM-AUTH-007, TC-AUTH-005, spec 30 §30.3)."""

import asyncio
from collections.abc import Awaitable, Callable
from typing import Any

import httpx2
import pytest

from app.core.settings import Settings
from app.modules.auth.sms import (
    SentSms,
    SinkSmsProvider,
    SmsError,
    SmsSender,
    sms_sender_for,
)
from hangmu_test_sinks.app import create_app as create_sink

PHONE = "+84900000001"  # fictional; messages only ever reach the sink
TEXT = "Ma xac thuc HangMU cua ban la 123456. Het han sau 5 phut. Khong chia se ma nay."

Scenario = Callable[[SmsSender, httpx2.AsyncClient], Awaitable[None]]


def run(scenario: Scenario) -> None:
    async def main() -> None:
        transport = httpx2.ASGITransport(app=create_sink())
        async with httpx2.AsyncClient(transport=transport, base_url="http://sink") as client:
            primary = SinkSmsProvider("primary", "http://sink", client)
            backup = SinkSmsProvider("backup", "http://sink", client)
            await scenario(SmsSender(primary, backup), client)

    asyncio.run(main())


async def mode(client: httpx2.AsyncClient, provider: str, value: str) -> None:
    response = await client.put(f"/test/sms/providers/{provider}", json={"mode": value})
    assert response.status_code == 204


def test_the_primary_carries_the_message() -> None:
    async def scenario(sender: SmsSender, client: httpx2.AsyncClient) -> None:
        sent = await sender.send(PHONE, TEXT, "challenge-1")
        assert sent.provider == "primary"
        otp = (await client.get("/test/sms/otp", params={"to": PHONE})).json()
        assert otp == {"code": "123456", "message_id": sent.message_id}

    run(scenario)


def test_a_refused_message_moves_to_the_backup_at_once() -> None:
    async def scenario(sender: SmsSender, client: httpx2.AsyncClient) -> None:
        await mode(client, "primary", "error")
        assert (await sender.send(PHONE, TEXT, "challenge-1")).provider == "backup"
        await mode(client, "primary", "down")
        assert (await sender.send(PHONE, TEXT, "challenge-2")).provider == "backup"

    run(scenario)


def test_tc_auth_005_a_failed_delivery_report_sends_the_resend_through_the_backup() -> None:
    async def scenario(sender: SmsSender, client: httpx2.AsyncClient) -> None:
        await mode(client, "primary", "dlr_failed")
        first = await sender.send(PHONE, TEXT, "challenge-1")
        assert first.provider == "primary"  # accepted; the DLR says failed afterwards
        resend = await sender.send(PHONE, TEXT, "challenge-1", previous=first)
        assert resend.provider == "backup"

    run(scenario)


def test_a_delivered_message_keeps_the_primary_for_the_resend() -> None:
    async def scenario(sender: SmsSender, _: httpx2.AsyncClient) -> None:
        first = await sender.send(PHONE, TEXT, "challenge-1")
        assert (await sender.send(PHONE, TEXT, "challenge-1", previous=first)).provider == "primary"
        unknown = SentSms("primary", "no-such-message")  # no DLR yet is not a failure
        assert (await sender.send(PHONE, TEXT, "c", previous=unknown)).provider == "primary"

    run(scenario)


def test_no_aggregator_left_raises_without_personal_data() -> None:
    async def scenario(sender: SmsSender, client: httpx2.AsyncClient) -> None:
        await mode(client, "primary", "down")
        await mode(client, "backup", "error")
        with pytest.raises(SmsError) as failed:
            await sender.send(PHONE, TEXT, "challenge-1")
        assert PHONE not in str(failed.value) and "123456" not in str(failed.value)

    run(scenario)


def test_unreachable_aggregators_are_errors() -> None:
    async def main() -> None:
        def refuse(request: httpx2.Request) -> httpx2.Response:
            raise httpx2.ConnectError("refused", request=request)

        async with httpx2.AsyncClient(transport=httpx2.MockTransport(refuse)) as client:
            provider = SinkSmsProvider("primary", "http://sink", client)
            with pytest.raises(SmsError, match="primary: ConnectError"):
                await provider.send(PHONE, TEXT, "challenge-1")

    asyncio.run(main())


def test_every_hand_over_is_counted(metric_points: Callable[[str], list[Any]]) -> None:
    def count(outcome: str) -> float:
        points = metric_points("hangmu.sms.sent")
        return sum(p.value for p in points if p.attributes.get("outcome") == outcome)

    before = (count("accepted"), count("error"))

    async def scenario(sender: SmsSender, client: httpx2.AsyncClient) -> None:
        await mode(client, "primary", "error")
        await sender.send(PHONE, TEXT, "challenge-1")

    run(scenario)
    assert (count("accepted"), count("error")) == (before[0] + 1, before[1] + 1)


def test_the_sink_is_a_test_hook_never_used_in_production() -> None:
    hooks = ["local", "ci", "staging"]  # qa.test_hooks.allowed_envs
    client = httpx2.AsyncClient()
    assert sms_sender_for(Settings(app_env="local"), hooks, client) is None  # no SMS configured
    sink = {"sms_provider": "sink", "sms_sink_url": "http://localhost:8025"}
    assert isinstance(sms_sender_for(Settings(app_env="staging", **sink), hooks, client), SmsSender)
    with pytest.raises(RuntimeError, match="test hook"):
        sms_sender_for(Settings(app_env="production", **sink), hooks, client)
    with pytest.raises(RuntimeError, match="SMS_PROVIDER is required"):
        sms_sender_for(Settings(app_env="production"), hooks, client)
    with pytest.raises(RuntimeError, match="SMS_SINK_URL"):
        sms_sender_for(Settings(app_env="ci", sms_provider="sink"), hooks, client)
