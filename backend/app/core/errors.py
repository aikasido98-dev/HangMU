"""Error envelope and common error codes owned by spec 03 §3.2.1.

Codes are a contract: add, never rename. Module codes carry the module prefix (``AUTH_``, ``COMM_``,
...) and are registered by the owning module with ``register_error``. ``message`` is for logs only;
clients map ``code`` to Vietnamese text (spec 03 §3.2).
"""

from __future__ import annotations

from enum import StrEnum
from http import HTTPStatus
from typing import Any


class CoreError(StrEnum):
    BAD_REQUEST = "BAD_REQUEST"
    CURSOR_INVALID = "CURSOR_INVALID"
    IDEMPOTENCY_KEY_REQUIRED = "IDEMPOTENCY_KEY_REQUIRED"
    AUTH_REQUIRED = "AUTH_REQUIRED"
    AUTH_TOKEN_EXPIRED = "AUTH_TOKEN_EXPIRED"  # noqa: S105 - error code, not a secret
    AUTH_SESSION_REVOKED = "AUTH_SESSION_REVOKED"
    AUTH_REFRESH_REUSED = "AUTH_REFRESH_REUSED"
    AUTH_REFRESH_INVALID = "AUTH_REFRESH_INVALID"
    FORBIDDEN = "FORBIDDEN"
    ACCOUNT_SUSPENDED = "ACCOUNT_SUSPENDED"
    ACCOUNT_RESTRICTED = "ACCOUNT_RESTRICTED"
    FEATURE_DISABLED = "FEATURE_DISABLED"
    CONSENT_REQUIRED = "CONSENT_REQUIRED"
    SCOPE_INSUFFICIENT = "SCOPE_INSUFFICIENT"
    NOT_FOUND = "NOT_FOUND"
    STATE_TRANSITION_INVALID = "STATE_TRANSITION_INVALID"
    IDEMPOTENCY_IN_PROGRESS = "IDEMPOTENCY_IN_PROGRESS"
    PRECONDITION_FAILED = "PRECONDITION_FAILED"
    PRECONDITION_REQUIRED = "PRECONDITION_REQUIRED"
    PAYLOAD_TOO_LARGE = "PAYLOAD_TOO_LARGE"
    VALIDATION_FAILED = "VALIDATION_FAILED"
    IDEMPOTENCY_KEY_REUSED = "IDEMPOTENCY_KEY_REUSED"
    CONTENT_BLOCKED = "CONTENT_BLOCKED"
    APP_VERSION_UNSUPPORTED = "APP_VERSION_UNSUPPORTED"
    RATE_LIMITED = "RATE_LIMITED"
    INTERNAL_ERROR = "INTERNAL_ERROR"
    SERVICE_UNAVAILABLE = "SERVICE_UNAVAILABLE"
    UPSTREAM_UNAVAILABLE = "UPSTREAM_UNAVAILABLE"
    UPSTREAM_TIMEOUT = "UPSTREAM_TIMEOUT"
    MAINTENANCE = "MAINTENANCE"


_REGISTRY: dict[str, HTTPStatus] = {}


def _core(status: HTTPStatus, *codes: CoreError) -> None:
    for code in codes:
        _REGISTRY[code.value] = status


E = CoreError
_core(HTTPStatus.BAD_REQUEST, E.BAD_REQUEST, E.CURSOR_INVALID, E.IDEMPOTENCY_KEY_REQUIRED)
_core(
    HTTPStatus.UNAUTHORIZED,
    E.AUTH_REQUIRED,
    E.AUTH_TOKEN_EXPIRED,
    E.AUTH_SESSION_REVOKED,
    E.AUTH_REFRESH_REUSED,
    E.AUTH_REFRESH_INVALID,
)
_core(
    HTTPStatus.FORBIDDEN,
    E.FORBIDDEN,
    E.ACCOUNT_SUSPENDED,
    E.ACCOUNT_RESTRICTED,
    E.FEATURE_DISABLED,
    E.CONSENT_REQUIRED,
    E.SCOPE_INSUFFICIENT,
)
_core(HTTPStatus.NOT_FOUND, E.NOT_FOUND)
_core(HTTPStatus.CONFLICT, E.STATE_TRANSITION_INVALID, E.IDEMPOTENCY_IN_PROGRESS)
_core(HTTPStatus.PRECONDITION_FAILED, E.PRECONDITION_FAILED)
_core(HTTPStatus.PRECONDITION_REQUIRED, E.PRECONDITION_REQUIRED)
_core(HTTPStatus.REQUEST_ENTITY_TOO_LARGE, E.PAYLOAD_TOO_LARGE)
_core(
    HTTPStatus.UNPROCESSABLE_ENTITY,
    E.VALIDATION_FAILED,
    E.IDEMPOTENCY_KEY_REUSED,
    E.CONTENT_BLOCKED,
)
_core(HTTPStatus.UPGRADE_REQUIRED, E.APP_VERSION_UNSUPPORTED)
_core(HTTPStatus.TOO_MANY_REQUESTS, E.RATE_LIMITED)
_core(HTTPStatus.INTERNAL_SERVER_ERROR, E.INTERNAL_ERROR)
_core(HTTPStatus.SERVICE_UNAVAILABLE, E.SERVICE_UNAVAILABLE, E.UPSTREAM_UNAVAILABLE, E.MAINTENANCE)
_core(HTTPStatus.GATEWAY_TIMEOUT, E.UPSTREAM_TIMEOUT)


def register_error(code: str, status: HTTPStatus) -> str:
    """Register a module error code; re-registering with another status is a programming error."""
    known = _REGISTRY.get(code)
    if known is not None and known != status:
        raise ValueError(f"error code {code} already registered with status {int(known)}")
    _REGISTRY[code] = status
    return code


def status_of(code: str) -> HTTPStatus:
    try:
        return _REGISTRY[code]
    except KeyError:
        raise KeyError(f"unregistered error code {code}") from None


def registered_codes() -> dict[str, HTTPStatus]:
    return dict(_REGISTRY)


class AppError(Exception):
    """Raise anywhere in request handling to return the standard error envelope."""

    def __init__(
        self,
        code: str,
        message: str = "",
        *,
        details: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> None:
        super().__init__(message or code)
        self.code = code
        self.status = status_of(code)
        self.message = message or code
        self.details = details
        self.headers = headers or {}


def envelope(
    code: str, message: str, request_id: str | None, details: dict[str, Any] | None = None
) -> dict[str, Any]:
    return {
        "error": {"code": code, "message": message, "details": details, "request_id": request_id}
    }
