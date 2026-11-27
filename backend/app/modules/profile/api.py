"""REST endpoints of spec 11 §11.6 for the caller's own profile (DEC-060 mục 5, ASM-395, DEC-064).

``GET /me`` returns the whole profile with the seven visibility levels and the version as ETag; a
session waiting for AUTH-13 sees only the nickname and avatar, since its holder may not own the
account (ASM-399). ``PATCH /me`` writes under If-Match; while the account is pending it is the
AUTH-03 step. ``GET /nicknames/availability`` answers only yes or no.
"""

from __future__ import annotations

from datetime import timedelta
from typing import Annotated, Any
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request, Response
from pydantic import BaseModel, ConfigDict, Field

from app.core.concurrency import etag, if_match_version
from app.core.ratelimit import (
    STATE_KEY,
    Bucket,
    LimitClass,
    RateLimiter,
    Rule,
    caller_subject,
    limit_class_of,
)
from app.modules.auth.guard import Caller, scoped
from app.modules.auth.tokens import OWNER_CHECK

from .follows import Follows
from .lists import FollowLists
from .service import Me, ProfileChange, ProfileService
from .views import ProfileViews
from .visibility import FIELDS, Level

router = APIRouter(prefix="/api/v1")
Reader = Annotated[
    Caller,
    Depends(scoped("pending", "user", "limited.suspended", "limited.deletion", OWNER_CHECK)),
]
Writer = Annotated[Caller, Depends(scoped("pending", "user"))]
Member = Annotated[Caller, Depends(scoped("user"))]

# Profiles and follow lists count against reads and profile views (11 §11.10, DEC-064 item 9).
VIEW_RULES = (
    Rule("ratelimit.read.per_minute", timedelta(minutes=1)),
    Rule("sec.abuse.profile_views_per_hour", timedelta(hours=1)),
)


async def count_view(request: Request) -> None:
    limiter: RateLimiter | None = request.app.state.rate_limiter
    if limiter is None:
        return
    buckets = [Bucket(rule, caller_subject(request)) for rule in VIEW_RULES]
    decision = await limiter.check(LimitClass.PROFILE_VIEW, buckets)
    if decision is not None:
        setattr(request.state, STATE_KEY, decision)


Viewing = Depends(count_view)


class VisibilityIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    bio: Level | None = None
    favorite_player_text: Level | None = None
    favorite_era_text: Level | None = None
    favorite_topics_text: Level | None = None
    fan_since_year: Level | None = None
    follow_lists: Level | None = None
    prediction_stats: Level | None = None


class ProfileIn(BaseModel):
    """JSON Merge Patch (HM-API-202); lengths here only bound the payload, the registry decides."""

    model_config = ConfigDict(extra="forbid")

    nickname: str | None = Field(default=None, min_length=1, max_length=100)
    avatar_preset: str | None = Field(default=None, min_length=1, max_length=64)
    bio: str | None = Field(default=None, max_length=2000)
    favorite_player_text: str | None = Field(default=None, max_length=500)
    favorite_era_text: str | None = Field(default=None, max_length=500)
    favorite_topics_text: str | None = Field(default=None, max_length=500)
    fan_since_year: int | None = Field(default=None, ge=1, le=9999)
    field_visibility: VisibilityIn | None = None
    avatar_media_id: UUID | None = None

    def change(self) -> ProfileChange:
        sent = self.model_fields_set
        levels = (
            self.field_visibility.model_dump(exclude_none=True) if self.field_visibility else {}
        )
        return ProfileChange(
            self.nickname,
            self.avatar_preset,
            {name: getattr(self, name) for name in FIELDS if name in sent},
            levels,
            self.avatar_media_id,
        )


def profiles_of(request: Request) -> ProfileService:
    service: ProfileService = request.app.state.profiles
    return service


def as_json(me: Me, response: Response) -> dict[str, Any]:
    response.headers["ETag"] = etag(me.version)
    return {
        "id": me.user_id,
        "status": me.status,
        "nickname": me.nickname,
        "avatar_preset": me.avatar_preset,
        "version": me.version,
        "next_step": me.next_step,
        **me.fields,
        "field_visibility": {key: level.value for key, level in me.visibility.items()},
        "counts": {"followers": me.followers, "following": me.following, "posts": me.posts},
        "nickname_changeable_at": me.nickname_changeable_at,
    }


@router.get("/me", openapi_extra=limit_class_of(LimitClass.READ))
async def read_me(request: Request, response: Response, caller: Reader) -> dict[str, Any]:
    me = await profiles_of(request).me(caller.user_id)
    if caller.claims.scope == OWNER_CHECK:
        # AUTH-13 shows the nickname and avatar only: the holder of a recycled number may not own
        # the account, so neither its id, status (a sanction) nor version goes out (ASM-399).
        return {
            "nickname": me.nickname,
            "avatar_preset": me.avatar_preset,
            "next_step": "confirm_owner",
        }
    return as_json(me, response)


@router.patch("/me", openapi_extra=limit_class_of(LimitClass.SOC))
async def update_me(
    body: ProfileIn,
    request: Request,
    response: Response,
    caller: Writer,
    version: Annotated[int, Depends(if_match_version)],
) -> dict[str, Any]:
    me = await profiles_of(request).update(caller.user_id, version, body.change())
    return as_json(me, response)


@router.get("/nicknames/availability", openapi_extra=limit_class_of(LimitClass.NICKNAME))
async def nickname_availability(
    request: Request, caller: Writer, nickname: Annotated[str, Query(min_length=1, max_length=100)]
) -> dict[str, bool]:
    return {"available": await profiles_of(request).available(caller.user_id, nickname)}


@router.get(
    "/users/{user_id}",
    openapi_extra=limit_class_of(LimitClass.PROFILE_VIEW),
    dependencies=[Viewing],
)
async def read_profile(user_id: UUID, request: Request, caller: Member) -> dict[str, Any]:
    views: ProfileViews = request.app.state.views
    view = await views.view(caller.user_id, user_id)
    return {
        "id": view.owner,
        **view.card,
        "counts": {"followers": view.followers, "following": view.following},
        "relationship": {"following": view.follows_owner, "followed_by": view.followed_by_owner},
    }


def follows_of(request: Request) -> Follows:
    follows: Follows = request.app.state.follows
    return follows


@router.put(
    "/users/{user_id}/follow", status_code=204, openapi_extra=limit_class_of(LimitClass.SOC)
)
async def follow(user_id: UUID, request: Request, caller: Member) -> Response:
    await follows_of(request).follow(caller.user_id, user_id)
    return Response(status_code=204)


@router.delete(
    "/users/{user_id}/follow", status_code=204, openapi_extra=limit_class_of(LimitClass.SOC)
)
async def unfollow(user_id: UUID, request: Request, caller: Member) -> Response:
    await follows_of(request).unfollow(caller.user_id, user_id)
    return Response(status_code=204)


Cursor = Annotated[str | None, Query(max_length=2048)]
Limit = Annotated[int | None, Query(ge=1)]


def lists_of(request: Request) -> FollowLists:
    lists: FollowLists = request.app.state.lists
    return lists


@router.get(
    "/users/{user_id}/followers",
    openapi_extra=limit_class_of(LimitClass.PROFILE_VIEW),
    dependencies=[Viewing],
)
async def followers(
    user_id: UUID, request: Request, caller: Member, cursor: Cursor = None, limit: Limit = None
) -> dict[str, Any]:
    page = await lists_of(request).page(caller.user_id, user_id, "followers", cursor, limit)
    return page.as_json()


@router.get(
    "/users/{user_id}/following",
    openapi_extra=limit_class_of(LimitClass.PROFILE_VIEW),
    dependencies=[Viewing],
)
async def following(
    user_id: UUID, request: Request, caller: Member, cursor: Cursor = None, limit: Limit = None
) -> dict[str, Any]:
    page = await lists_of(request).page(caller.user_id, user_id, "following", cursor, limit)
    return page.as_json()
