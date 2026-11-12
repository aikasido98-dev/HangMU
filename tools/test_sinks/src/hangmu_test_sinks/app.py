"""SMS sink: stands in for the primary and backup SMS aggregators (spec 30 §30.3, 10 HM-AUTH-007).

Aggregator side, called by the backend's sink provider:
  POST /sms/{provider}/messages {to, text, client_ref}  → 201 {message_id}
  GET  /sms/{provider}/messages/{message_id}            → {message_id, status} (DLR)
Test side, called by tests and the e2e harness:
  GET  /test/sms/messages?to=      messages, newest first
  GET  /test/sms/otp?to=           the code of the newest message to that number
  PUT  /test/sms/providers/{provider} {mode, delay_ms}: ok | error (500) | down (503) | dlr_failed
  DELETE /test/sms                 forget messages and modes

Run: ``uvicorn hangmu_test_sinks.app:create_app --factory --port 8025``. State is in memory.
"""

from __future__ import annotations

import asyncio
import re
import uuid
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Annotated, Literal

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

Provider = Literal["primary", "backup"]
_CODE = re.compile(r"\b(\d{4,8})\b")


class Mode(StrEnum):
    OK = "ok"
    ERROR = "error"
    DOWN = "down"
    DLR_FAILED = "dlr_failed"


class SendIn(BaseModel):
    to: str
    text: str = Field(max_length=160)  # one GSM-7 segment (HM-AUTH-007)
    client_ref: str


class Control(BaseModel):
    mode: Mode = Mode.OK
    delay_ms: int = Field(default=0, ge=0, le=30_000)


class MessageOut(BaseModel):
    message_id: str
    provider: Provider
    to: str
    text: str
    client_ref: str
    status: Literal["delivered", "failed"]


@dataclass
class Sink:
    messages: list[MessageOut] = field(default_factory=list)
    controls: dict[str, Control] = field(default_factory=dict)


def create_app() -> FastAPI:
    sink = Sink()
    app = FastAPI(title="Hang MU test sinks", docs_url=None, redoc_url=None)

    @app.post("/sms/{provider}/messages", status_code=201)
    async def send(provider: Provider, body: SendIn) -> dict[str, str]:
        control = sink.controls.get(provider, Control())
        if control.delay_ms:
            await asyncio.sleep(control.delay_ms / 1000)
        if control.mode == Mode.DOWN:
            raise HTTPException(503, "aggregator down")
        if control.mode == Mode.ERROR:
            raise HTTPException(500, "provider error")
        status: Literal["delivered", "failed"] = (
            "failed" if control.mode == Mode.DLR_FAILED else "delivered"
        )
        message = MessageOut(
            message_id=str(uuid.uuid4()), provider=provider, status=status, **body.model_dump()
        )
        sink.messages.append(message)
        return {"message_id": message.message_id}

    @app.get("/sms/{provider}/messages/{message_id}")
    async def delivery(provider: Provider, message_id: str) -> dict[str, str]:
        for message in sink.messages:
            if message.message_id == message_id and message.provider == provider:
                return {"message_id": message_id, "status": message.status}
        raise HTTPException(404, "unknown message")

    @app.get("/test/sms/messages")
    async def messages(to: Annotated[str | None, Query()] = None) -> list[MessageOut]:
        return [m for m in reversed(sink.messages) if to is None or m.to == to]

    @app.get("/test/sms/otp")
    async def otp(to: Annotated[str, Query()]) -> dict[str, str]:
        for message in reversed(sink.messages):
            if message.to == to and (match := _CODE.search(message.text)):
                return {"code": match.group(1), "message_id": message.message_id}
        raise HTTPException(404, "no code sent to this number")

    @app.put("/test/sms/providers/{provider}", status_code=204)
    async def control(provider: Provider, body: Control) -> None:
        sink.controls[provider] = body

    @app.delete("/test/sms", status_code=204)
    async def reset() -> None:
        sink.messages.clear()
        sink.controls.clear()

    return app
