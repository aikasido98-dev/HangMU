import asyncio
import sys
from collections.abc import AsyncIterator
from typing import Any

import pytest
from sqlalchemy import text

from app.core.config import DbConfigSource
from app.core.db import Database

from .conftest import alembic


@pytest.fixture
def anyio_backend() -> tuple[str, dict[str, Any]]:
    return (
        "asyncio",
        {"loop_factory": asyncio.SelectorEventLoop} if sys.platform == "win32" else {},
    )


@pytest.fixture
async def db(fresh_database: str) -> AsyncIterator[Database]:
    alembic(fresh_database, "upgrade", "head")
    database = Database(fresh_database)
    yield database
    await database.dispose()


@pytest.mark.anyio
async def test_seed_adds_missing_keys_and_never_overwrites_running_values(db: Database) -> None:
    async with db.transaction() as session:  # a value changed earlier through ADM-08
        await session.execute(
            text(
                "INSERT INTO config_entries (key, value, version)"
                " VALUES ('feature.ai.enabled', 'false', 3)"
            )
        )
    source = DbConfigSource(db)
    inserted = await source.seed({"feature.ai.enabled": True, "api.page.max_size": 50})
    assert inserted == 1
    assert await source.load() == {"feature.ai.enabled": False, "api.page.max_size": 50}
