"""Sign-in and step-up with a security key (spec 19.6; ADM-01; S2, S6, S7). Only the BFF calls
these, from inside the allowlist (S3); it keeps the session token in its cookie (DEC-067 item 3)."""

from __future__ import annotations

from typing import Annotated, Any
from uuid import UUID

from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel, Field

from app.core.ratelimit import LimitClass, limit_class_of

from .gate import AdminRoute
from .security_keys import SecurityKeys
from .staff import StaffCaller, StaffGuard, any_staff

router = APIRouter(prefix="/api/v1/admin/auth", route_class=AdminRoute)
Staff = Annotated[StaffCaller, Depends(any_staff)]
ADMIN = limit_class_of(LimitClass.ADMIN)
CLIENT_UA_HEADER = "x-hm-client-ua"


class Assertion(BaseModel):
    challenge_id: UUID
    credential: dict[str, Any] = Field(description="PublicKeyCredential as JSON (WebAuthn L3)")


def _keys(request: Request) -> SecurityKeys:
    keys: SecurityKeys = request.app.state.security_keys
    return keys


@router.post("/webauthn/options", openapi_extra=ADMIN)
async def staff_sign_in_options(request: Request) -> Any:
    guard: StaffGuard = request.app.state.staff_guard
    guard.client_ip(request)
    return await _keys(request).sign_in_options()


@router.post("/webauthn/verify", openapi_extra=ADMIN)
async def staff_sign_in(request: Request, body: Assertion) -> Any:
    guard: StaffGuard = request.app.state.staff_guard
    ip = guard.client_ip(request)
    agent = request.headers.get(CLIENT_UA_HEADER)
    done = await _keys(request).sign_in(body.challenge_id, body.credential, ip, agent)
    async with request.app.state.database.transaction() as session:
        staff = await guard.describe(session, done.staff_id)
    return {
        "session_token": done.token,
        "session_expires_at": done.expires_at,
        "staff": staff,
        "roles": sorted(done.grants.roles),
        "permissions": sorted(done.grants.permissions),
    }


@router.post("/step-up/options", openapi_extra=ADMIN)
async def staff_step_up_options(request: Request, caller: Staff) -> Any:
    return await _keys(request).step_up_options(caller)


@router.post("/step-up/verify", openapi_extra=ADMIN)
async def staff_step_up(request: Request, caller: Staff, body: Assertion) -> Any:
    when = await _keys(request).step_up(caller, body.challenge_id, body.credential)
    return {"last_auth_at": when}
