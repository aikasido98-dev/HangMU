"""REST endpoints of spec 20 §20.6 for consents and the current legal documents.

``GET /legal/documents/current`` is public. It returns the Markdown inline instead of a web URL,
because the public static pages need the .vn domain of X-02 (ASM-394). Consents can be read and
changed with the pending, user and limited scopes (AUTH-09 comes before activation).
"""

from __future__ import annotations

import re
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Request, Response
from pydantic import BaseModel, ConfigDict, Field

from app.core.ratelimit import LimitClass, limit_class_of
from app.modules.auth.guard import Caller, scoped

from .consents import ConsentChange, ConsentService

router = APIRouter(prefix="/api/v1")
Anyone = Annotated[
    Caller, Depends(scoped("user", "pending", "limited.suspended", "limited.deletion"))
]


class ConsentIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    action: Literal["grant", "withdraw"]
    document_version: str | None = Field(default=None, pattern=r"^[0-9]+\.[0-9]+$")
    surface: str | None = Field(default=None, pattern=r"^[A-Z]{2,6}-[0-9]{2}$")  # screen ID


_APP_VERSION = re.compile(r"[0-9A-Za-z.+-]{1,32}")


def _app_version(header: str | None) -> str | None:
    """``X-App-Version`` as sent, or nothing when it is not a version string."""
    return header if header and _APP_VERSION.fullmatch(header) else None


def _locale(accept_language: str | None) -> str | None:
    """First language tag of ``Accept-Language`` (``vi-VN,vi;q=0.9`` → ``vi-VN``)."""
    tag = (accept_language or "").split(",", 1)[0].split(";", 1)[0].strip()
    return tag[:16] or None


def consents_of(request: Request) -> ConsentService:
    service: ConsentService = request.app.state.consents
    return service


@router.get("/legal/documents/current", openapi_extra=limit_class_of(LimitClass.READ))
async def current_documents(request: Request) -> dict[str, object]:
    documents = await consents_of(request).documents()
    return {
        "data": [
            {
                "doc_type": d.doc_type,
                "version": d.version,
                "hash": d.content_hash,
                "effective_at": d.effective_at,
                "content_md": d.content_md,
            }
            for d in sorted(documents.values(), key=lambda d: d.doc_type)
        ]
    }


@router.get("/me/consents", openapi_extra=limit_class_of(LimitClass.READ))
async def my_consents(request: Request, caller: Anyone) -> dict[str, object]:
    service = consents_of(request)
    async with request.app.state.database.transaction() as session:
        latest = await service.latest(session, caller.user_id)
    return {
        "data": [
            {
                "type": row.consent_type,
                "granted": row.action == "grant",
                "document_version": row.document_version,
                "occurred_at": row.occurred_at,
            }
            for row in latest.values()
        ]
    }


@router.put(
    "/me/consents/{consent_type}", status_code=204, openapi_extra=limit_class_of(LimitClass.READ)
)
async def change_consent(
    consent_type: str, body: ConsentIn, request: Request, caller: Anyone
) -> Response:
    """Naturally idempotent: the state is the latest row, so a repeat leaves the same state.

    The evidence of HM-PRIV-512 comes from the body (``surface``) and the headers every client
    sends (``X-App-Version``, P-F HM-API-207; ``Accept-Language``). Never the IP.
    """
    change = ConsentChange(
        consent_type,
        body.action,
        body.document_version,
        surface=body.surface,
        app_version=_app_version(request.headers.get("x-app-version")),
        locale=_locale(request.headers.get("accept-language")),
    )
    await consents_of(request).change(caller.user_id, change)
    return Response(status_code=204)
