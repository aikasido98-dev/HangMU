"""REST endpoints of spec 12 §12.6 for comments and replies (DEC-065 items 3, 6, 8 and 13).

``POST /posts/{id}/comments`` holds its Idempotency-Key in the business transaction, like posts.
``PATCH`` reads If-Match in the handler so a caller who is not the author gets 404 first. A comment
answered to its author carries its version as ETag.
"""

from __future__ import annotations

from typing import Annotated, Any
from uuid import UUID

from fastapi import APIRouter, Query, Request, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.concurrency import if_match_header
from app.core.idempotency import store_of
from app.core.ratelimit import LimitClass, limit_class_of

from .api import IDS_BOUND, TEXT_BOUND, Key, Member, tagged
from .comments import CommentDraft, Comments
from .threads import Threads

router = APIRouter(prefix="/api/v1")
Cursor = Annotated[str | None, Query(max_length=2048)]
Limit = Annotated[int | None, Query(ge=1)]


class CommentIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    body: str = Field(max_length=TEXT_BOUND)
    parent_comment_id: UUID | None = None
    mention_user_ids: list[UUID] = Field(default_factory=list, max_length=IDS_BOUND)


class CommentEdit(BaseModel):
    model_config = ConfigDict(extra="forbid")

    body: str = Field(max_length=TEXT_BOUND)
    mention_user_ids: list[UUID] = Field(default_factory=list, max_length=IDS_BOUND)


def comments_of(request: Request) -> Comments:
    comments: Comments = request.app.state.comments
    return comments


def threads_of(request: Request) -> Threads:
    threads: Threads = request.app.state.threads
    return threads


@router.get("/posts/{post_id}/comments", openapi_extra=limit_class_of(LimitClass.READ))
async def list_comments(
    post_id: UUID, request: Request, caller: Member, cursor: Cursor = None, limit: Limit = None
) -> dict[str, Any]:
    page = await threads_of(request).top_level(caller.user_id, post_id, cursor, limit)
    return page.as_json()


@router.post(
    "/posts/{post_id}/comments", status_code=201, openapi_extra=limit_class_of(LimitClass.WRITE)
)
async def create_comment(
    post_id: UUID, body: CommentIn, request: Request, caller: Member, ident: Key
) -> JSONResponse:
    comments, store = comments_of(request), store_of(request)
    draft = CommentDraft(body.body, body.parent_comment_id, tuple(body.mention_user_ids))

    async def work(session: AsyncSession) -> dict[str, Any]:
        return await comments.create(session, caller.user_id, post_id, draft)

    return await store.execute_atomic(ident, 201, work, with_etag=True)


@router.get("/comments/{comment_id}/replies", openapi_extra=limit_class_of(LimitClass.READ))
async def list_replies(
    comment_id: UUID,
    request: Request,
    caller: Member,
    cursor: Cursor = None,
    limit: Limit = None,
) -> dict[str, Any]:
    return await threads_of(request).replies(caller.user_id, comment_id, cursor, limit)


@router.patch("/comments/{comment_id}", openapi_extra=limit_class_of(LimitClass.WRITE))
async def edit_comment(
    comment_id: UUID, body: CommentEdit, request: Request, response: Response, caller: Member
) -> dict[str, Any]:
    draft = CommentDraft(body.body, None, tuple(body.mention_user_ids))
    expected = if_match_header(request)
    comment = await comments_of(request).edit(caller.user_id, comment_id, expected, draft)
    return tagged(comment, response)


@router.delete(
    "/comments/{comment_id}", status_code=204, openapi_extra=limit_class_of(LimitClass.WRITE)
)
async def delete_comment(comment_id: UUID, request: Request, caller: Member) -> Response:
    await comments_of(request).delete(caller.user_id, comment_id)
    return Response(status_code=204)
