"""Map every error raised while handling a request to the spec 03 §3.2.1 envelope."""

from __future__ import annotations

from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from .errors import AppError, CoreError, envelope, status_of
from .request_context import request_id_var

_FIELD_CODES = {
    "missing": "REQUIRED",
    "string_too_short": "TOO_SHORT",
    "string_too_long": "TOO_LONG",
    "too_short": "TOO_SHORT",
    "too_long": "TOO_LONG",
}
_LOCATIONS = {"body", "query", "path", "header", "cookie"}
_HTTP_STATUS_CODES = {
    400: CoreError.BAD_REQUEST,
    401: CoreError.AUTH_REQUIRED,
    403: CoreError.FORBIDDEN,
    404: CoreError.NOT_FOUND,
    405: CoreError.NOT_FOUND,  # do not reveal which methods exist (ASM, spec 03 §3.2.1 404 row)
    413: CoreError.PAYLOAD_TOO_LARGE,
    429: CoreError.RATE_LIMITED,
}


def _response(
    code: str,
    message: str,
    details: dict[str, Any] | None = None,
    headers: dict[str, str] | None = None,
) -> JSONResponse:
    return JSONResponse(
        envelope(code, message, request_id_var.get(), details),
        status_code=int(status_of(code)),
        headers=headers,
    )


async def _app_error(_: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, AppError)
    return _response(exc.code, exc.message, exc.details, exc.headers)


async def _validation_error(_: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, RequestValidationError)
    errors = exc.errors()
    if any(e.get("type") == "json_invalid" for e in errors):
        return _response(CoreError.BAD_REQUEST, "malformed JSON body")
    fields = []
    for err in errors:
        loc = [str(p) for p in err.get("loc", ()) if str(p) not in _LOCATIONS]
        fields.append({"field": ".".join(loc), "code": _FIELD_CODES.get(err["type"], "INVALID")})
    return _response(CoreError.VALIDATION_FAILED, "request validation failed", {"fields": fields})


async def _http_error(_: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, StarletteHTTPException)
    code = _HTTP_STATUS_CODES.get(exc.status_code, CoreError.INTERNAL_ERROR)
    # A wrong method answers exactly like a missing path, message included (19 S3 for /admin).
    detail = "Not Found" if exc.status_code == 405 else str(exc.detail)
    return _response(code, detail)


def install_error_handlers(app: FastAPI) -> None:
    app.add_exception_handler(AppError, _app_error)
    app.add_exception_handler(RequestValidationError, _validation_error)
    app.add_exception_handler(StarletteHTTPException, _http_error)
