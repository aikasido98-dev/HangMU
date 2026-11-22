"""REST endpoints of spec 12 §12.6 for posts (DEC-065).

``POST /posts`` requires an Idempotency-Key held in the business transaction, so copies sent at
once all get the first answer (AC-COMM-01, DEC-065 item 13). ``PATCH`` reads If-Match itself: a
caller who is not the author gets 404 before any 428 or 412 (DEC-065 item 3). A post answered to
its author carries its version as ETag; others get neither (DEC-065 item 16).
"""

from __future__ import annotations

from typing import Annotated, Any
from uuid import UUID

from fastapi import APIRouter, Depends, Request, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.concurrency import etag, if_match_header
from app.core.idempotency import IdempotencyKey, IdempotencyStore, idempotency_key, store_of
from app.core.ratelimit import LimitClass, limit_class_of
from app.modules.auth.guard import Caller, scoped

from .posts import Draft, Posts

router = APIRouter(prefix="/api/v1")
Member = Annotated[Caller, Depends(scoped("user"))]
Store = Annotated[IdempotencyStore, Depends(store_of)]
Key = Annotated[IdempotencyKey, Depends(idempotency_key)]

# Bounds of the payload only; the registry decides the limits (comm.post.max_chars, …).
TEXT_BOUND = 40_000
IDS_BOUND = 50


class PostIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    body: str = Field(default="", max_length=TEXT_BOUND)
    media_ids: list[UUID] = Field(default_factory=list, max_length=IDS_BOUND)
    mention_user_ids: list[UUID] = Field(default_factory=list, max_length=IDS_BOUND)


class PostEdit(BaseModel):
    model_config = ConfigDict(extra="forbid")

    body: str = Field(max_length=TEXT_BOUND)
    mention_user_ids: list[UUID] = Field(default_factory=list, max_length=IDS_BOUND)


def posts_of(request: Request) -> Posts:
    posts: Posts = request.app.state.posts
    return posts


def tagged(post: dict[str, Any], response: Response) -> dict[str, Any]:
    if "version" in post:
        response.headers["ETag"] = etag(post["version"])
    return post


@router.post("/posts", status_code=201, openapi_extra=limit_class_of(LimitClass.WRITE))
async def create_post(
    body: PostIn, request: Request, caller: Member, store: Store, ident: Key
) -> JSONResponse:
    posts = posts_of(request)
    draft = Draft(body.body, tuple(body.media_ids), tuple(body.mention_user_ids))

    async def work(session: AsyncSession) -> dict[str, Any]:
        return await posts.create(session, caller.user_id, draft)

    return await store.execute_atomic(ident, 201, work, with_etag=True)


@router.get("/posts/{post_id}", openapi_extra=limit_class_of(LimitClass.READ))
async def read_post(
    post_id: UUID, request: Request, response: Response, caller: Member
) -> dict[str, Any]:
    return tagged(await posts_of(request).read(caller.user_id, post_id), response)


@router.patch("/posts/{post_id}", openapi_extra=limit_class_of(LimitClass.WRITE))
async def edit_post(
    post_id: UUID, body: PostEdit, request: Request, response: Response, caller: Member
) -> dict[str, Any]:
    draft = Draft(body.body, (), tuple(body.mention_user_ids))
    post = await posts_of(request).edit(caller.user_id, post_id, if_match_header(request), draft)
    return tagged(post, response)


@router.delete("/posts/{post_id}", status_code=204, openapi_extra=limit_class_of(LimitClass.WRITE))
async def delete_post(post_id: UUID, request: Request, caller: Member) -> Response:
    await posts_of(request).delete(caller.user_id, post_id)
    return Response(status_code=204)
