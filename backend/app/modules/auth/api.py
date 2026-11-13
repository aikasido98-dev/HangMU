"""REST endpoints of spec 10 §10.6: OTP start and resend.

Both are anonymous commands with an Idempotency-Key scoped to ``X-Installation-Id`` (ASM-390); the
body's ``installation_id`` must match it. Limits and invite checks live in OtpService (rate-limit
class ``otp``); the reply never says whether the number has an account (HM-AUTH-003).
"""

from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AppError, CoreError
from app.core.idempotency import IdempotencyKey, IdempotencyStore, idempotency_key, store_of
from app.core.ratelimit import LimitClass, limit_class_of

from .otp import PHONE_INVALID, OtpRequest, OtpService
from .phone import normalize_vn_mobile

router = APIRouter(prefix="/api/v1")


class OtpStartIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    phone: str = Field(min_length=1, max_length=32)
    invite_code: str | None = Field(default=None, min_length=1, max_length=32)
    installation_id: UUID
    attestation: str | None = Field(default=None, max_length=8192)  # risk signal only (DEC-044)


class OtpResendIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    challenge_id: UUID


def otp_service(request: Request) -> OtpService:
    service: OtpService | None = request.app.state.otp
    if service is None:  # local run without a database
        raise AppError(CoreError.SERVICE_UNAVAILABLE, "accounts need a database")
    return service


Otp = Annotated[OtpService, Depends(otp_service)]
Store = Annotated[IdempotencyStore, Depends(store_of)]
Key = Annotated[IdempotencyKey, Depends(idempotency_key)]


def _installation(request: Request, declared: UUID | None = None) -> UUID:
    header = request.headers.get("x-installation-id", "")
    try:
        installation = UUID(header)
    except ValueError:
        raise AppError(CoreError.BAD_REQUEST, "X-Installation-Id must be a UUID") from None
    if declared is not None and declared != installation:
        raise AppError(CoreError.BAD_REQUEST, "installation_id must match X-Installation-Id")
    return installation


def _ip(request: Request) -> str | None:
    return request.client.host if request.client else None


@router.post("/auth/otp/start", openapi_extra=limit_class_of(LimitClass.OTP))
async def start_otp(
    body: OtpStartIn, request: Request, otp: Otp, store: Store, ident: Key
) -> JSONResponse:
    installation = _installation(request, body.installation_id)
    prefixes = request.app.state.config.value("auth.phone.vn_mobile_prefixes")
    phone = normalize_vn_mobile(body.phone, prefixes)
    if phone is None:
        raise AppError(
            PHONE_INVALID,
            "not a Vietnamese mobile number",
            details={"fields": [{"field": "phone", "code": "INVALID"}]},
        )
    otp_request = OtpRequest(phone, installation, _ip(request), body.invite_code)

    async def work(_: AsyncSession) -> dict[str, object]:
        started = await otp.start(otp_request)
        return {
            "challenge_id": started.challenge_id,
            "resend_after_seconds": started.resend_after_seconds,
        }

    return await store.execute(ident, 201, work)


@router.post("/auth/otp/resend", openapi_extra=limit_class_of(LimitClass.OTP))
async def resend_otp(
    body: OtpResendIn, request: Request, otp: Otp, store: Store, ident: Key
) -> JSONResponse:
    installation = _installation(request)

    async def work(_: AsyncSession) -> dict[str, object]:
        started = await otp.resend(body.challenge_id, installation, _ip(request))
        return {
            "challenge_id": started.challenge_id,
            "resend_after_seconds": started.resend_after_seconds,
        }

    return await store.execute(ident, 201, work)
