"""Optimistic concurrency with ETag and If-Match (spec 03 §3.2.2, P-F F.4 HM-API-213, AC-API-12).

Editable aggregates expose ``version`` as the ETag ``"v<version>"``. A PATCH must send If-Match:
missing → 428 PRECONDITION_REQUIRED; stale → 412 PRECONDITION_FAILED with ``current_version``.
The write itself is a compare-and-set: ``UPDATE … WHERE id = :id AND version = :expected``.
"""

from __future__ import annotations

import re

from fastapi import Request

from .errors import AppError, CoreError

_ETAG = re.compile(r'^"v(\d+)"$')


def etag(version: int) -> str:
    return f'"v{version}"'


def if_match_version(request: Request) -> int:
    """Dependency for PATCH: the version the client last saw."""
    header = request.headers.get("If-Match")
    if header is None:
        raise AppError(CoreError.PRECONDITION_REQUIRED, "If-Match header is required")
    match = _ETAG.match(header.strip())
    if match is None:
        raise AppError(CoreError.PRECONDITION_FAILED, "If-Match does not name a version")
    return int(match.group(1))


def if_match_header(request: Request) -> int | None:
    """If-Match read by a handler whose 404 must come before 428 and 412 (DEC-065 item 3): None
    when absent; 0, which no version matches, when it does not name a version."""
    header = request.headers.get("If-Match")
    if header is None:
        return None
    match = _ETAG.match(header.strip())
    return int(match.group(1)) if match else 0


def check_version(expected: int | None, current_version: int) -> None:
    """The 428 and 412 of ``if_match_version``, once the resource is known to be the caller's."""
    if expected is None:
        raise AppError(CoreError.PRECONDITION_REQUIRED, "If-Match header is required")
    if expected != current_version:
        raise stale_version(current_version)


def stale_version(current_version: int) -> AppError:
    return AppError(
        CoreError.PRECONDITION_FAILED,
        "resource changed",
        details={"current_version": current_version},
    )
