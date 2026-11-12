"""AC-API-12: two PATCH with the same If-Match → one succeeds, the other gets 412."""

import asyncio
import sys
from collections.abc import AsyncIterator
from typing import Annotated, Any
from uuid import UUID, uuid7

import httpx2
import pytest
from fastapi import Depends, FastAPI
from sqlalchemy import text

from app.core.concurrency import etag, if_match_version, stale_version
from app.core.db import Database
from app.core.errors import AppError, CoreError
from app.core.http_errors import install_error_handlers

from .conftest import alembic


@pytest.fixture
def anyio_backend() -> tuple[str, dict[str, Any]]:
    return (
        "asyncio",
        {"loop_factory": asyncio.SelectorEventLoop} if sys.platform == "win32" else {},
    )


@pytest.fixture
async def client(fresh_database: str) -> AsyncIterator[tuple[httpx2.AsyncClient, UUID]]:
    alembic(fresh_database, "upgrade", "head")
    db, probe = Database(fresh_database), uuid7()
    async with db.transaction() as session:
        await session.execute(
            text(
                "CREATE TABLE probes (id uuid PRIMARY KEY, name text,"
                " version integer NOT NULL DEFAULT 1)"
            )
        )
        await session.execute(
            text("INSERT INTO probes (id, name) VALUES (:id, 'a')"), {"id": probe}
        )
    app = FastAPI()
    install_error_handlers(app)

    @app.patch("/probes/{probe_id}")
    async def rename(
        probe_id: UUID, name: str, expected: Annotated[int, Depends(if_match_version)]
    ) -> dict[str, int]:
        async with db.transaction() as session:
            new = (
                await session.execute(
                    text(
                        "UPDATE probes SET name = :name, version = version + 1"
                        " WHERE id = :id AND version = :expected RETURNING version"
                    ),
                    {"name": name, "id": probe_id, "expected": expected},
                )
            ).scalar()
            if new is None:
                current = (
                    await session.execute(
                        text("SELECT version FROM probes WHERE id = :id"), {"id": probe_id}
                    )
                ).scalar()
                raise stale_version(current) if current else AppError(CoreError.NOT_FOUND)
        return {"version": int(new)}

    transport = httpx2.ASGITransport(app=app)
    async with httpx2.AsyncClient(transport=transport, base_url="http://test") as http:
        yield http, probe
    await db.dispose()


@pytest.mark.anyio
async def test_ac_api_12_only_one_of_two_concurrent_patches_wins(
    client: tuple[httpx2.AsyncClient, UUID],
) -> None:
    http, probe = client
    responses = await asyncio.gather(
        *(
            http.patch(f"/probes/{probe}", params={"name": name}, headers={"If-Match": etag(1)})
            for name in ("b", "c")
        )
    )
    assert sorted(r.status_code for r in responses) == [200, 412]
    loser = next(r for r in responses if r.status_code == 412).json()["error"]
    assert (loser["code"], loser["details"]) == ("PRECONDITION_FAILED", {"current_version": 2})
