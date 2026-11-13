"""``SmsSender``: OTP messages through two domestic aggregators (spec 10 HM-AUTH-007, DEC-001).

The primary goes first. If it refuses the message or cannot be reached, the same send moves to the
backup at once. If its delivery report (DLR) says the message failed, the resend of that challenge
goes through the backup (TC-AUTH-005). Logs and errors name the aggregator, never the number or
the text.
"""

from __future__ import annotations

import logging
from collections.abc import Collection
from dataclasses import dataclass
from datetime import timedelta
from typing import Protocol

import httpx2
from opentelemetry import metrics

from app.core.settings import Settings

_log = logging.getLogger("hangmu.auth.sms")
SMS_TIMEOUT = timedelta(seconds=5)  # per aggregator call; then the backup is tried
_SENT = metrics.get_meter("hangmu.auth").create_counter(
    "hangmu.sms.sent", unit="1", description="SMS handed to an aggregator, by outcome"
)


class SmsError(Exception):
    """An aggregator refused the message or could not be reached."""


@dataclass(frozen=True, slots=True)
class SentSms:
    provider: str  # otp_challenges.sent_via
    message_id: str  # otp_challenges.provider_message_id


class SmsProvider(Protocol):
    name: str

    async def send(self, to_e164: str, text: str, client_ref: str) -> str:
        """Hand one message over and return the aggregator's message id; raise SmsError."""
        ...

    async def delivery_failed(self, message_id: str) -> bool:
        """True only when the DLR says the message was not delivered."""
        ...


class SmsSender:
    def __init__(self, primary: SmsProvider, backup: SmsProvider) -> None:
        self._providers = {primary.name: primary, backup.name: backup}
        self._order = (primary, backup)

    async def send(
        self, to_e164: str, text: str, client_ref: str, *, previous: SentSms | None = None
    ) -> SentSms:
        """Send one message; ``previous`` is the last SMS of the same challenge when resending."""
        primary, backup = self._order
        order = self._order
        if (
            previous is not None
            and previous.provider == primary.name
            and await self._delivery_failed(primary, previous.message_id)
        ):
            order = (backup, primary)
        for provider in order:
            try:
                message_id = await provider.send(to_e164, text, client_ref)
            except SmsError as exc:
                _SENT.add(1, {"provider": provider.name, "outcome": "error"})
                _log.warning("SMS aggregator failed", extra={"provider": provider.name, "err": exc})
                continue
            _SENT.add(1, {"provider": provider.name, "outcome": "accepted"})
            return SentSms(provider.name, message_id)
        raise SmsError("every SMS aggregator failed")

    async def _delivery_failed(self, provider: SmsProvider, message_id: str) -> bool:
        try:
            return await provider.delivery_failed(message_id)
        except SmsError as exc:  # no DLR yet is not a failure
            _log.warning("DLR unavailable", extra={"provider": provider.name, "err": exc})
            return False


class SinkSmsProvider:
    """An aggregator that speaks the SMS sink protocol (tools/test_sinks): local, CI, staging.

    Real aggregators get their own adapters once the brandname is registered (X-09).
    """

    def __init__(self, name: str, base_url: str, client: httpx2.AsyncClient) -> None:
        self.name = name
        self._url = f"{base_url.rstrip('/')}/sms/{name}/messages"
        self._client = client

    async def send(self, to_e164: str, text: str, client_ref: str) -> str:
        body = {"to": to_e164, "text": text, "client_ref": client_ref}
        response = await self._call("POST", self._url, body)
        if response.status_code != httpx2.codes.CREATED:
            raise SmsError(f"{self.name}: HTTP {response.status_code}")
        return str(response.json()["message_id"])

    async def delivery_failed(self, message_id: str) -> bool:
        response = await self._call("GET", f"{self._url}/{message_id}")
        if response.status_code != httpx2.codes.OK:
            raise SmsError(f"{self.name}: HTTP {response.status_code}")
        return bool(response.json()["status"] == "failed")

    async def _call(
        self, method: str, url: str, body: dict[str, str] | None = None
    ) -> httpx2.Response:
        try:
            return await self._client.request(method, url, json=body)
        except httpx2.HTTPError as exc:
            raise SmsError(f"{self.name}: {type(exc).__name__}") from None


def sms_sender_for(
    settings: Settings, test_hook_envs: Collection[str], client: httpx2.AsyncClient
) -> SmsSender | None:
    """The configured aggregators; ``None`` in local and ci without SMS_PROVIDER."""
    if settings.sms_provider is None:
        if settings.app_env in ("local", "ci"):
            return None
        raise RuntimeError("SMS_PROVIDER is required outside local and ci")
    if settings.app_env not in test_hook_envs:  # spec 30 §30.3: test hooks never in production
        raise RuntimeError(f"the SMS sink is a test hook and cannot run in {settings.app_env}")
    if not settings.sms_sink_url:
        raise RuntimeError("SMS_SINK_URL is required with SMS_PROVIDER=sink")
    url = settings.sms_sink_url
    return SmsSender(
        SinkSmsProvider("primary", url, client), SinkSmsProvider("backup", url, client)
    )
