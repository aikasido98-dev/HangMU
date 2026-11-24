"""Posts and comments written straight to PostgreSQL, writers of a given account age, and checks run
in a transaction (slice 04 tests; spec 12 §12.7). Texts are fictional."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from datetime import datetime, timedelta
from types import SimpleNamespace
from typing import Any
from uuid import UUID, uuid7

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AppError
from app.modules.community.gates import Writer

from .people import T0

Check = Callable[[AsyncSession], Awaitable[Any]]


def young(user: UUID, band: str = "18_plus") -> Writer:
    return Writer(user, band, T0, False)  # younger than modr.premod.new_account_hours


def settled(user: UUID, band: str = "18_plus") -> Writer:
    return Writer(user, band, T0 - timedelta(days=30), False)


async def add_post(
    w: SimpleNamespace, author: UUID, at: datetime, status: str = "published"
) -> UUID:
    post = uuid7()
    await w.sql(
        "INSERT INTO posts (id, author_id, body, status, created_at, published_at,"
        " status_changed_at) VALUES (:i, :a, 'Bài cũ', :s, :t, :p, :t)",
        i=post,
        a=author,
        s=status,
        t=at,
        p=at if status == "published" else None,
    )
    return post


async def add_comment(
    w: SimpleNamespace,
    post: UUID,
    author: UUID,
    at: datetime,
    status: str = "published",
    *,
    parent: UUID | None = None,
) -> UUID:
    comment = uuid7()
    await w.sql(
        "INSERT INTO comments (id, post_id, author_id, parent_comment_id, body, status, created_at)"
        " VALUES (:i, :p, :a, :parent, 'Đồng ý', :s, :t)",
        i=comment,
        p=post,
        a=author,
        parent=parent,
        s=status,
        t=at,
    )
    return comment


async def refusal(w: SimpleNamespace, check: Check) -> AppError:
    with pytest.raises(AppError) as failed:
        async with w.db.transaction() as session:
            await check(session)
    return failed.value


async def passes(w: SimpleNamespace, check: Check) -> Any:
    async with w.db.transaction() as session:
        return await check(session)
