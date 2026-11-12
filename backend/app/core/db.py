"""PostgreSQL access: SQLAlchemy 2 async with psycopg 3 (spec 03 §3.6, P-L ADR-004)."""

from __future__ import annotations

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from sqlalchemy import MetaData, QueuePool, text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

_log = logging.getLogger("hangmu.db")

# Connections per process (SQLAlchemy defaults); usage is exported for the pool alert (03 §3.11).
POOL_SIZE = 5
MAX_OVERFLOW = 10

# Deterministic constraint names so migrations and models agree.
metadata = MetaData(
    naming_convention={
        "ix": "ix_%(table_name)s_%(column_0_N_name)s",
        "uq": "uq_%(table_name)s_%(column_0_N_name)s",
        "ck": "ck_%(table_name)s_%(constraint_name)s",
        "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
        "pk": "pk_%(table_name)s",
    }
)


class Database:
    def __init__(self, url: str) -> None:
        # Sessions run in UTC whatever the server default is (spec 03 §3.6).
        self.engine: AsyncEngine = create_async_engine(
            url,
            pool_pre_ping=True,
            pool_size=POOL_SIZE,
            max_overflow=MAX_OVERFLOW,
            connect_args={"options": "-c timezone=UTC"},
        )
        self.sessions = async_sessionmaker(self.engine, expire_on_commit=False)

    @asynccontextmanager
    async def transaction(self) -> AsyncIterator[AsyncSession]:
        """One business transaction: domain rows, audit and outbox commit together (HM-GOV-010)."""
        async with self.sessions() as session, session.begin():
            yield session

    async def ping(self) -> bool:
        try:
            async with self.engine.connect() as conn:
                await conn.execute(text("SELECT 1"))
        except Exception as exc:  # readiness reports any failure as not ready
            _log.warning("database ping failed: %s", type(exc).__name__)
            return False
        return True

    def pool_usage(self) -> float:
        """Share of the pool's connections in use, 0–1 (alert ``nfr.alert.db_pool.page_pct``)."""
        pool = self.engine.pool
        if not isinstance(pool, QueuePool):
            return 0.0
        return pool.checkedout() / (POOL_SIZE + MAX_OVERFLOW)

    async def dispose(self) -> None:
        await self.engine.dispose()
