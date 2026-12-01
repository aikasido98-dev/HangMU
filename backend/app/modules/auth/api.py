"""REST endpoints of spec 10 §10.6: OTP start, resend and verify; refresh; logout; sessions;
onboarding identity; the account screen; the AUTH-13 answer; the phone change of AUTH-14.

Start and resend are anonymous commands with an Idempotency-Key scoped to ``X-Installation-Id``
(ASM-390); the body's ``installation_id`` must match it. Limits and invite checks live in OtpService
(rate-limit class ``otp``); the reply never says whether the number has an account (HM-AUTH-003).
Verify is naturally idempotent (a used code is refused) and counted in the ``auth`` class.
"""

from __future__ import annotations

from dataclasses import asdict
from datetime import date
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AppError, CoreError
from app.core.idempotency import IdempotencyKey, IdempotencyStore, idempotency_key, store_of
from app.core.ratelimit import Bucket, LimitClass, RateLimiter, caller_subject, limit_class_of

from .account import AccountService
from .guard import Caller, Guard, scoped
from .login import PER_IP_DEVICE, LoginService, VerifyRequest
from .onboarding import OnboardingService
from .otp import PHONE_INVALID, OtpRequest, OtpService
from .owner import OwnerConfirmation
from .phone import normalize_vn_mobile
from .phone_change import PhoneChange
from .refresh import RefreshService
from .sessions import Device, SessionService
from .tokens import OWNER_CHECK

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


class DeviceIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    platform: Literal["ios", "android", "web"]  # web: the fan web app (CR-295)
    model: str | None = Field(default=None, max_length=64)
    os_version: str | None = Field(default=None, max_length=32)
    app_version: str = Field(min_length=1, max_length=32)


class OtpVerifyIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    challenge_id: UUID
    code: str = Field(pattern=r"^[0-9]{4,8}$")
    installation_id: UUID
    device: DeviceIn


class RefreshIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    refresh_token: str = Field(min_length=20, max_length=128)


def refresh_service(request: Request) -> RefreshService:
    service: RefreshService | None = request.app.state.refresh
    if service is None:
        raise AppError(CoreError.SERVICE_UNAVAILABLE, "accounts need a database")
    return service


def login_service(request: Request) -> LoginService:
    service: LoginService | None = request.app.state.login
    if service is None:
        raise AppError(CoreError.SERVICE_UNAVAILABLE, "accounts need a database")
    return service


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


def _vn_mobile(request: Request, raw: str, field: str) -> str:
    phone = normalize_vn_mobile(
        raw, request.app.state.config.value("auth.phone.vn_mobile_prefixes")
    )
    if phone is None:
        raise AppError(
            PHONE_INVALID,
            "not a Vietnamese mobile number",
            details={"fields": [{"field": field, "code": "INVALID"}]},
        )
    return phone


def _ip(request: Request) -> str | None:
    return request.client.host if request.client else None


@router.post("/auth/otp/start", openapi_extra=limit_class_of(LimitClass.OTP))
async def start_otp(
    body: OtpStartIn, request: Request, otp: Otp, store: Store, ident: Key
) -> JSONResponse:
    installation = _installation(request, body.installation_id)
    phone = _vn_mobile(request, body.phone, "phone")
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


@router.post("/auth/otp/verify", openapi_extra=limit_class_of(LimitClass.AUTH))
async def verify_otp(
    body: OtpVerifyIn, request: Request, login: Annotated[LoginService, Depends(login_service)]
) -> JSONResponse:
    """Naturally idempotent: a used code is refused, so a retry never opens a second session."""
    device = Device(
        body.device.platform, body.device.app_version, body.device.model, body.device.os_version
    )
    verify = VerifyRequest(body.challenge_id, body.code, body.installation_id, device, _ip(request))
    done = await login.verify(verify)
    payload = {
        "access_token": done.access_token,
        "refresh_token": done.refresh_token,
        "expires_in": done.expires_in,
        "next_step": done.next_step,
        "user": {"id": str(done.user_id), "status": done.status},
    }
    return JSONResponse(payload, headers={"Cache-Control": "no-store"})


@router.post("/auth/refresh", openapi_extra=limit_class_of(LimitClass.AUTH))
async def refresh(
    body: RefreshIn,
    request: Request,
    service: Annotated[RefreshService, Depends(refresh_service)],
) -> JSONResponse:
    limiter: RateLimiter | None = request.app.state.rate_limiter
    if limiter is not None:  # auth class: per IP + installation, fails closed without Redis
        bucket = Bucket(PER_IP_DEVICE, f"refresh:{caller_subject(request)}")
        await limiter.check(LimitClass.AUTH, [bucket])
    pair = await service.refresh(body.refresh_token, _ip(request))
    return JSONResponse(pair.as_json(), headers={"Cache-Control": "no-store"})


@router.post("/auth/logout", status_code=204, openapi_extra=limit_class_of(LimitClass.AUTH))
async def logout(
    request: Request,
    caller: Annotated[
        Caller,
        Depends(scoped("user", "pending", "limited.suspended", "limited.deletion", OWNER_CHECK)),
    ],
) -> Response:
    sessions: SessionService = request.app.state.sessions
    guard: Guard = request.app.state.guard
    async with request.app.state.database.transaction() as session:
        await sessions.revoke(session, [caller.session_id], "logout")
        await sessions.log(session, caller.user_id, caller.session_id, "logout", _ip(request))
    await guard.forget([caller.session_id])
    return Response(status_code=204)


Member = Annotated[Caller, Depends(scoped("user"))]
Signed = Annotated[  # any signed-in session; the service decides with 409 (10 §10.6)
    Caller,
    Depends(scoped(OWNER_CHECK, "pending", "user", "limited.suspended", "limited.deletion")),
]
Holder = Annotated[Caller, Depends(scoped("user", "limited.suspended", "limited.deletion"))]


@router.get("/me/account", openapi_extra=limit_class_of(LimitClass.READ))
async def my_account(request: Request, caller: Holder) -> dict[str, object]:
    """AUTH-10: the owner's number and birth date, half hidden; status; deletion date."""
    service: AccountService = request.app.state.accounts
    return asdict(await service.get(caller.user_id))


@router.get("/me/sessions", openapi_extra=limit_class_of(LimitClass.SOC))
async def my_sessions(request: Request, caller: Member) -> dict[str, object]:
    sessions: SessionService = request.app.state.sessions
    async with request.app.state.database.transaction() as session:
        rows = await sessions.active(session, caller.user_id)
    return {
        "data": [
            {
                "id": str(row.id),
                "platform": row.platform,
                "device_model": row.device_model,
                "app_version": row.app_version,
                "created_at": row.created_at,
                "last_seen_at": row.last_seen_at,
                "current": row.id == caller.session_id,
            }
            for row in rows
        ]
    }


@router.delete("/me/sessions", status_code=204, openapi_extra=limit_class_of(LimitClass.SOC))
async def end_sessions(
    request: Request, caller: Member, scope: Annotated[Literal["others", "all"], Query()]
) -> Response:
    """AC-AUTH-03: end the other sessions, or every session including this one."""
    sessions: SessionService = request.app.state.sessions
    async with request.app.state.database.transaction() as session:
        ids = [row.id for row in await sessions.active(session, caller.user_id)]
        if scope == "others":
            ids = [sid for sid in ids if sid != caller.session_id]
        reason = "logout_others" if scope == "others" else "logout_all"
        await sessions.revoke(session, ids, reason)
    await request.app.state.guard.forget(ids)
    return Response(status_code=204)


@router.delete(
    "/me/sessions/{session_id}", status_code=204, openapi_extra=limit_class_of(LimitClass.SOC)
)
async def end_session(request: Request, caller: Member, session_id: UUID) -> Response:
    sessions: SessionService = request.app.state.sessions
    async with request.app.state.database.transaction() as session:
        mine = {row.id for row in await sessions.active(session, caller.user_id)}
        if session_id not in mine:  # other people's sessions look like no session at all
            raise AppError(CoreError.NOT_FOUND, "no such session")
        reason = "logout" if session_id == caller.session_id else "logout_others"
        await sessions.revoke(session, [session_id], reason)
    await request.app.state.guard.forget([session_id])
    return Response(status_code=204)


class OwnerAnswerIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    decision: Literal["mine", "not_mine"]


@router.post("/auth/owner-confirmation", openapi_extra=limit_class_of(LimitClass.AUTH))
async def owner_confirmation(
    body: OwnerAnswerIn, request: Request, caller: Signed, store: Store, ident: Key
) -> JSONResponse:
    """AUTH-13, answered once; the client then refreshes with the token it holds (ASM-400)."""
    service: OwnerConfirmation = request.app.state.owner_confirmation
    guard: Guard = request.app.state.guard
    revoked: list[UUID] = []

    async def work(session: AsyncSession) -> dict[str, object]:
        who = (caller.user_id, caller.session_id)
        step, ended = await service.answer(session, who, body.decision, _ip(request))
        revoked.extend(ended)
        return {"next_step": step}

    response = await store.execute(ident, 200, work)
    await guard.forget(revoked)
    return response


class IdentityIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    full_name: str = Field(min_length=1, max_length=100)  # kept as typed (10.3 mục 9)
    birth_date: date


@router.post("/me/onboarding/identity", openapi_extra=limit_class_of(LimitClass.AUTH))
async def onboarding_identity(
    body: IdentityIn,
    request: Request,
    caller: Annotated[Caller, Depends(scoped("pending"))],
    store: Store,
    ident: Key,
) -> JSONResponse:
    """AUTH-08 (HM-AUTH-501–503): once per account; under 16 the next step is the guardian."""
    if not body.full_name.strip():
        raise AppError(
            CoreError.VALIDATION_FAILED,
            "full name is blank",
            details={"fields": [{"field": "full_name", "code": "REQUIRED"}]},
        )
    service: OnboardingService = request.app.state.onboarding

    async def work(_: AsyncSession) -> dict[str, object]:
        done = await service.identity(caller.user_id, body.full_name, body.birth_date)
        return {"next_step": done.next_step}

    return await store.execute(ident, 200, work)


class PhoneChangeIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    new_phone: str = Field(min_length=1, max_length=32)


class ChallengePair(BaseModel):
    model_config = ConfigDict(extra="forbid")

    new: UUID
    old: UUID


class CodePair(BaseModel):
    model_config = ConfigDict(extra="forbid")

    new: str = Field(pattern=r"^[0-9]{4,8}$")
    old: str = Field(pattern=r"^[0-9]{4,8}$")


class PhoneChangeVerifyIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    challenge_ids: ChallengePair
    codes: CodePair


@router.post("/me/phone-change", openapi_extra=limit_class_of(LimitClass.OTP))
async def start_phone_change(
    body: PhoneChangeIn, request: Request, caller: Member, store: Store, ident: Key
) -> JSONResponse:
    """AUTH-14 step 1: a code to the new number and one to the current number (ASM-401)."""
    phone = _vn_mobile(request, body.new_phone, "new_phone")
    service: PhoneChange = request.app.state.phone_change

    async def work(_: AsyncSession) -> dict[str, object]:
        started = await service.start((caller.user_id, caller.session_id), phone, _ip(request))
        return {
            "challenge_ids": {"new": started.new, "old": started.old},
            "resend_after_seconds": started.resend_after_seconds,
        }

    return await store.execute(ident, 200, work)


@router.post(
    "/me/phone-change/verify", status_code=204, openapi_extra=limit_class_of(LimitClass.OTP)
)
async def verify_phone_change(
    body: PhoneChangeVerifyIn, request: Request, caller: Member, store: Store, ident: Key
) -> Response:
    """AUTH-14 step 2: both codes; then every other session ends (TC-AUTH-011)."""
    service: PhoneChange = request.app.state.phone_change
    guard: Guard = request.app.state.guard
    revoked: list[UUID] = []

    async def work(_: AsyncSession) -> None:
        pair = (body.challenge_ids.new, body.challenge_ids.old)
        codes = (body.codes.new, body.codes.old)
        revoked.extend(await service.verify((caller.user_id, caller.session_id), pair, codes))

    done = await store.execute(ident, 204, work)
    await guard.forget(revoked)
    return Response(status_code=204) if done.status_code == 204 else done
