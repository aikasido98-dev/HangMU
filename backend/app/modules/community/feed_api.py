"""REST endpoints of spec 12 §12.6 for the feed, one member's posts and mention candidates (R17–R19,
R44; HM-COMM-107, 110, 111, 122, 126; DEC-065 items 10, 11 and 16).

This router comes before the profile router: ``/users/mention-candidates`` must not be read as
``/users/{user_id}``.
"""

from __future__ import annotations

from typing import Annotated, Any, Literal

from fastapi import APIRouter, Query, Request

from app.core.ratelimit import LimitClass, limit_class_of

from .api import Member
from .feed import Feed

router = APIRouter(prefix="/api/v1")
Cursor = Annotated[str | None, Query(max_length=2048)]
Limit = Annotated[int | None, Query(ge=1)]


def feed_of(request: Request) -> Feed:
    feed: Feed = request.app.state.feed
    return feed


@router.get("/feed", openapi_extra=limit_class_of(LimitClass.READ))
async def read_feed(
    request: Request,
    caller: Member,
    filter: Annotated[Literal["latest", "following"], Query()] = "latest",
    cursor: Cursor = None,
    limit: Limit = None,
) -> dict[str, Any]:
    return (await feed_of(request).page(caller.user_id, filter, cursor, limit)).as_json()
