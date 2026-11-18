"""REST endpoints of spec 11 §11.6 that AUTH-03 needs (DEC-060 mục 5, ASM-395).

``GET /me`` is the minimal read of P-F F.5: status, nickname, avatar, version and the next
onboarding step, with the version as ETag. ``PATCH /me`` writes under If-Match; while the account
is pending it is the AUTH-03 step. ``GET /nicknames/availability`` answers only yes or no.
"""

from __future__ import annotations

from dataclasses import replace
from typing import Annotated

from fastapi import APIRouter, Depends, Query, Request, Response
from pydantic import BaseModel, ConfigDict, Field

from app.core.concurrency import etag, if_match_version
from app.core.ratelimit import LimitClass, limit_class_of
from app.modules.auth.guard import Caller, scoped
from app.modules.auth.tokens import OWNER_CHECK

from .service import Me, ProfileChange, ProfileService

router = APIRouter(prefix="/api/v1")
Reader = Annotated[
    Caller,
    Depends(scoped("pending", "user", "limited.suspended", "limited.deletion", OWNER_CHECK)),
]
Writer = Annotated[Caller, Depends(scoped("pending", "user"))]


class ProfileIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    nickname: str | None = Field(default=None, min_length=1, max_length=100)
    avatar_preset: str | None = Field(default=None, min_length=1, max_length=64)


def profiles_of(request: Request) -> ProfileService:
    service: ProfileService = request.app.state.profiles
    return service


def as_json(me: Me, response: Response) -> dict[str, object]:
    response.headers["ETag"] = etag(me.version)
    return {
        "id": me.user_id,
        "status": me.status,
        "nickname": me.nickname,
        "avatar_preset": me.avatar_preset,
        "version": me.version,
        "next_step": me.next_step,
    }


@router.get("/me", openapi_extra=limit_class_of(LimitClass.READ))
async def read_me(request: Request, response: Response, caller: Reader) -> dict[str, object]:
    me = await profiles_of(request).me(caller.user_id)
    if caller.claims.scope == OWNER_CHECK:  # AUTH-13 shows this nickname and avatar (ASM-399)
        me = replace(me, next_step="confirm_owner")
    return as_json(me, response)


@router.patch("/me", openapi_extra=limit_class_of(LimitClass.SOC))
async def update_me(
    body: ProfileIn,
    request: Request,
    response: Response,
    caller: Writer,
    version: Annotated[int, Depends(if_match_version)],
) -> dict[str, object]:
    change = ProfileChange(body.nickname, body.avatar_preset)
    return as_json(await profiles_of(request).update(caller.user_id, version, change), response)


@router.get("/nicknames/availability", openapi_extra=limit_class_of(LimitClass.NICKNAME))
async def nickname_availability(
    request: Request, caller: Writer, nickname: Annotated[str, Query(min_length=1, max_length=100)]
) -> dict[str, bool]:
    return {"available": await profiles_of(request).available(caller.user_id, nickname)}
