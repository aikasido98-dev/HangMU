"""REST endpoints of spec 12 §12.6 for comments and replies (DEC-065 items 3, 6, 8 and 13).

``POST /posts/{id}/comments`` holds its Idempotency-Key in the business transaction, like posts.
``PATCH`` reads If-Match in the handler so a caller who is not the author gets 404 first. A comment
answered to its author carries its version as ETag.
"""

from __future__ import annotations

from typing import Annotated, Any
from uuid import UUID

from fastapi import APIRouter, Query, Request

from app.core.ratelimit import LimitClass, limit_class_of

from .api import Member
from .threads import Threads

router = APIRouter(prefix="/api/v1")
Cursor = Annotated[str | None, Query(max_length=2048)]
Limit = Annotated[int | None, Query(ge=1)]


def threads_of(request: Request) -> Threads:
    threads: Threads = request.app.state.threads
    return threads


@router.get("/posts/{post_id}/comments", openapi_extra=limit_class_of(LimitClass.READ))
async def list_comments(
    post_id: UUID, request: Request, caller: Member, cursor: Cursor = None, limit: Limit = None
) -> dict[str, Any]:
    page = await threads_of(request).top_level(caller.user_id, post_id, cursor, limit)
    return page.as_json()


@router.get("/comments/{comment_id}/replies", openapi_extra=limit_class_of(LimitClass.READ))
async def list_replies(
    comment_id: UUID,
    request: Request,
    caller: Member,
    cursor: Cursor = None,
    limit: Limit = None,
) -> dict[str, Any]:
    return await threads_of(request).replies(caller.user_id, comment_id, cursor, limit)
