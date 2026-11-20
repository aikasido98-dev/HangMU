"""Running configuration and feature flags (spec 03 §3.7, P-L §L.6, 19 §19.3.4 C8, AC-OPS-11).

Running values live in ``config_entries`` (changed only through ADM-08); missing keys are seeded
from the registry, existing rows are never overwritten. Each process caches the values and
refreshes them every ``config.refresh_interval_seconds``. When the source has not answered for
``config.cache.max_stale_seconds`` — or never answered since start-up — gate and release flags
fall back to ``false``; kill switches and parameters keep their last known value (ASM-386).
"""

from __future__ import annotations

import json
import logging
from collections.abc import Awaitable, Callable
from datetime import datetime, timedelta
from typing import Any, Protocol

from fastapi import Request
from sqlalchemy import text

from app.core.clock import Clock
from app.core.db import Database
from app.core.errors import AppError, CoreError

from .registry import Entry, Registry

_log = logging.getLogger("hangmu.config")


class ConfigSource(Protocol):
    async def load(self) -> dict[str, Any]: ...
    async def seed(self, defaults: dict[str, Any]) -> int: ...


class MemoryConfigSource:
    """Source without a database (unit tests, local runs without DATABASE_URL)."""

    def __init__(self) -> None:
        self.values: dict[str, Any] = {}
        self.fail = False

    async def load(self) -> dict[str, Any]:
        if self.fail:
            raise ConnectionError("config source unavailable")
        return dict(self.values)

    async def seed(self, defaults: dict[str, Any]) -> int:
        missing = {k: v for k, v in defaults.items() if k not in self.values}
        self.values.update(missing)
        return len(missing)


class DbConfigSource:
    def __init__(self, db: Database) -> None:
        self._db = db

    async def load(self) -> dict[str, Any]:
        async with self._db.transaction() as session:
            rows = await session.execute(text("SELECT key, value FROM config_entries"))
            return {str(key): value for key, value in rows}

    async def seed(self, defaults: dict[str, Any]) -> int:
        statement = text(
            "INSERT INTO config_entries (key, value) VALUES (:key, CAST(:value AS jsonb))"
            " ON CONFLICT (key) DO NOTHING"
        )
        inserted = 0
        async with self._db.transaction() as session:
            for key, value in defaults.items():
                result = await session.execute(statement, {"key": key, "value": json.dumps(value)})
                inserted += int(getattr(result, "rowcount", 0))
        return inserted


def _matches(entry: Entry, value: Any) -> bool:
    if entry.type == "bool":
        return isinstance(value, bool)
    if entry.type == "int":
        return isinstance(value, int) and not isinstance(value, bool)
    if entry.type == "float":
        return isinstance(value, int | float) and not isinstance(value, bool)
    if entry.type == "str":
        return isinstance(value, str)
    return isinstance(value, list)


class ConfigService:
    def __init__(self, registry: Registry, source: ConfigSource, clock: Clock) -> None:
        self._registry = registry
        self._source = source
        self._clock = clock
        self._values: dict[str, Any] = {}
        self._loaded_at: datetime | None = None
        self.refresh_interval = timedelta(seconds=registry.value("config.refresh_interval_seconds"))
        self._max_stale = timedelta(seconds=registry.value("config.cache.max_stale_seconds"))

    async def start(self) -> None:
        """Seed missing keys and load once; a failure leaves gates closed until a refresh works."""
        defaults = {e.key: e.values[self._registry.env] for e in self._registry.entries()}
        try:
            await self._source.seed(defaults)
        except Exception as exc:  # the source may come back later
            _log.warning("config seed failed: %s", type(exc).__name__)
        await self.refresh()

    async def refresh(self) -> bool:
        try:
            loaded = await self._source.load()
        except Exception as exc:  # keep the last values; staleness is judged on read
            _log.warning("config refresh failed: %s", type(exc).__name__)
            return False
        values: dict[str, Any] = {}
        for entry in self._registry.entries():
            if entry.key not in loaded:
                continue
            if _matches(entry, loaded[entry.key]):
                values[entry.key] = loaded[entry.key]
            else:
                _log.error("config value has the wrong type", extra={"config_key": entry.key})
        self._values = values
        self._loaded_at = self._clock.now()
        return True

    @property
    def stale(self) -> bool:
        return self._loaded_at is None or self._clock.now() - self._loaded_at > self._max_stale

    def value(self, key: str) -> Any:
        entry = self._registry.entry(key)
        if entry.fail_safe is not None and (self.stale or key not in self._values):
            return entry.fail_safe
        return self._values.get(key, entry.values[self._registry.env])

    def enabled(self, flag: str) -> bool:
        entry = self._registry.entry(flag)
        if entry.flag is None:
            raise KeyError(f"{flag} is not a flag")
        return bool(self.value(flag))

    def client_config(self) -> dict[str, Any]:
        """GET /api/v1/config: evaluated flags, which clients use only to hide UI (spec 03 §3.7),
        and the parameters marked for clients, such as field limits (P-F F.7, DEC-064 item 10)."""
        return {
            "flags": {e.key: self.enabled(e.key) for e in self._registry.flags()},
            "values": {e.key: self.value(e.key) for e in self._registry.client_values()},
        }


def require_feature(flag: str) -> Callable[[Request], Awaitable[None]]:
    """Dependency: the API of a disabled feature answers 403 FEATURE_DISABLED (spec 03 §3.7)."""

    async def check(request: Request) -> None:
        config: ConfigService = request.app.state.config
        if not config.enabled(flag):
            raise AppError(CoreError.FEATURE_DISABLED, f"{flag} is off")

    return check
