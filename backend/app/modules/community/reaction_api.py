"""REST endpoints of spec 12 §12.6 for likes (R8, HM-COMM-113, HM-COMM-121; DEC-065 item 9).

``type`` is ``post`` or ``comment``; anything else is a 422. Both toggles answer
``{liked, reaction_count}`` and count against ``ratelimit.social_toggle.per_minute``.
"""

from __future__ import annotations

from typing import Annotated, Any, Literal
from uuid import UUID

from fastapi import APIRouter, Query, Request
from pydantic import BaseModel, ConfigDict, Field

from app.core.ratelimit import LimitClass, limit_class_of

from .api import Member
from .reactions import Reactions

router = APIRouter(prefix="/api/v1")
Target = Literal["post", "comment"]


class PageQuery(BaseModel):
    cursor: str | None = Field(default=None, max_length=2048)
    limit: int | None = Field(default=None, ge=1)


class ReactionIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    reaction_type: Literal["like"] = "like"


def reactions_of(request: Request) -> Reactions:
    reactions: Reactions = request.app.state.reactions
    return reactions


@router.put(
    "/targets/{target_type}/{target_id}/reaction", openapi_extra=limit_class_of(LimitClass.SOC)
)
async def like(
    target_type: Target, target_id: UUID, body: ReactionIn, request: Request, caller: Member
) -> dict[str, Any]:
    return await reactions_of(request).like(caller.user_id, target_type, target_id)


@router.delete(
    "/targets/{target_type}/{target_id}/reaction", openapi_extra=limit_class_of(LimitClass.SOC)
)
async def unlike(
    target_type: Target, target_id: UUID, request: Request, caller: Member
) -> dict[str, Any]:
    return await reactions_of(request).unlike(caller.user_id, target_type, target_id)


@router.get(
    "/targets/{target_type}/{target_id}/reactions", openapi_extra=limit_class_of(LimitClass.READ)
)
async def likers(
    target_type: Target,
    target_id: UUID,
    request: Request,
    caller: Member,
    paging: Annotated[PageQuery, Query()],
) -> dict[str, Any]:
    likers_of = reactions_of(request).likers
    page = await likers_of(caller.user_id, target_type, target_id, paging.cursor, paging.limit)
    return page.as_json()
