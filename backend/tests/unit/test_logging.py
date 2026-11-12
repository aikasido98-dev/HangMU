import json
import logging

from app.core.logging import JsonFormatter, configure_logging, scrub
from app.core.request_context import request_id_var


def test_scrub_masks_phone_email_and_tokens() -> None:
    text = scrub(
        "call 0912345678 or +84987654321, mail an.nguyen@example.vn, Bearer abcdefghijklmnop, "
        "jwt eyJhbGciOiJI.eyJzdWIiOiIxMjM0.c2lnbmF0dXJlXzE"
    )
    for leaked in (
        "0912345678",
        "+84987654321",
        "an.nguyen@example.vn",
        "abcdefghijklmnop",
        "eyJhbGciOiJI",
    ):
        assert leaked not in text
    assert scrub("order 123456789012") == "order 123456789012"


def test_formatter_redacts_sensitive_fields_and_adds_request_id() -> None:
    record = logging.makeLogRecord(
        {
            "msg": "otp sent to %s",
            "args": ("0912345678",),
            "otp": "123456",
            "phone_e164": "+84912345678",
            "attempt": 2,
            "levelname": "INFO",
            "name": "auth",
        }
    )
    token = request_id_var.set("01a1c7ee-0000-7000-8000-000000000000")
    try:
        line = json.loads(JsonFormatter().format(record))
    finally:
        request_id_var.reset(token)
    assert line["msg"] == "otp sent to [PHONE]"
    assert (line["otp"], line["phone_e164"], line["attempt"]) == ("[REDACTED]", "[REDACTED]", 2)
    assert line["request_id"].startswith("01a1c7ee")
    assert line["ts"].endswith("Z")


def test_uvicorn_logs_are_json_and_the_access_log_is_off() -> None:
    access, server = logging.getLogger("uvicorn.access"), logging.getLogger("uvicorn.error")
    server.addHandler(logging.NullHandler())  # as uvicorn's own logging config does
    configure_logging("INFO")
    assert access.disabled  # raw URLs, query strings and client IPs never reach the logs
    assert server.propagate and not server.handlers
