"""Per-request context: ``X-Request-Id`` and the last-resort error boundary (spec 03 §3.2, P-F F.1).

Every response carries a server-generated UUIDv7 ``X-Request-Id`` that is repeated in the error
envelope, logs and audit rows. ``X-Client-Request-Id`` is accepted for correlation only.
"""

from __future__ import annotations

import json
import logging
import re
import uuid
from contextvars import ContextVar

from starlette.datastructures import Headers, MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from .errors import CoreError, envelope

request_id_var: ContextVar[str | None] = ContextVar("request_id", default=None)
client_request_id_var: ContextVar[str | None] = ContextVar("client_request_id", default=None)

_CLIENT_ID = re.compile(r"^[A-Za-z0-9._:-]{1,64}$")
_log = logging.getLogger("hangmu.http")


class RequestContextMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        request_id = str(uuid.uuid7())
        client_id = Headers(scope=scope).get("x-client-request-id")
        rid_token = request_id_var.set(request_id)
        cid_token = client_request_id_var.set(
            client_id if client_id and _CLIENT_ID.match(client_id) else None
        )
        started = False

        async def send_with_id(message: Message) -> None:
            nonlocal started
            if message["type"] == "http.response.start":
                started = True
                MutableHeaders(scope=message).append("X-Request-Id", request_id)
            await send(message)

        try:
            await self.app(scope, receive, send_with_id)
        except Exception:
            _log.exception("unhandled error")
            if not started:
                body = json.dumps(
                    envelope(CoreError.INTERNAL_ERROR, "internal error", request_id)
                ).encode()
                await send_with_id(
                    {
                        "type": "http.response.start",
                        "status": 500,
                        "headers": [
                            (b"content-type", b"application/json"),
                            (b"content-length", str(len(body)).encode()),
                        ],
                    }
                )
                await send_with_id({"type": "http.response.body", "body": body})
        finally:
            request_id_var.reset(rid_token)
            client_request_id_var.reset(cid_token)
