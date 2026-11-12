"""ConfigService and flags (spec 03 §3.7, P-L §L.6, AC-OPS-11) with an in-memory source."""

import asyncio
from datetime import UTC, datetime, timedelta
from typing import Annotated

import pytest
from fastapi import Depends
from fastapi.testclient import TestClient

from app.core.clock import FrozenClock
from app.core.config import ConfigService, MemoryConfigSource, Registry, require_feature
from app.core.settings import Settings
from app.main import create_app

SETTINGS = Settings(app_env="ci")
REGISTRY = Registry.load(SETTINGS.config_dir, "ci")
MAX_STALE = timedelta(seconds=REGISTRY.value("config.cache.max_stale_seconds"))


def started(source: MemoryConfigSource) -> tuple[ConfigService, FrozenClock]:
    clock = FrozenClock(datetime(2026, 11, 12, 11, tzinfo=UTC))
    service = ConfigService(REGISTRY, source, clock)
    asyncio.run(service.start())
    return service, clock


def test_running_values_come_from_the_source() -> None:
    source = MemoryConfigSource()
    service, _ = started(source)
    assert service.enabled("feature.ai.enabled") is True  # staging value, inherited by ci
    source.values["feature.ai.enabled"] = False
    asyncio.run(service.refresh())
    assert service.enabled("feature.ai.enabled") is False
    assert source.values["api.idempotency.ttl_hours"] == 24  # missing keys were seeded


def test_ac_ops_11_lost_source_closes_flags_and_keeps_kill_switches() -> None:
    source = MemoryConfigSource()
    service, clock = started(source)
    source.fail = True
    clock.advance(MAX_STALE - timedelta(seconds=1))
    assert asyncio.run(service.refresh()) is False
    assert service.enabled("feature.ai.enabled") is True  # not stale yet
    clock.advance(timedelta(seconds=2))
    assert service.stale
    assert service.enabled("feature.ai.enabled") is False  # gate
    assert service.enabled("feature.srch.enabled") is False  # release
    assert service.enabled("ops.noti.push.enabled") is True  # kill switch keeps its value


def test_gates_stay_closed_until_the_source_answers_once() -> None:
    source = MemoryConfigSource()
    source.fail = True
    service, _ = started(source)
    assert service.enabled("feature.room.enabled") is False
    assert service.value("api.page.max_size") == 50  # parameters fall back to the registry
    source.fail = False
    asyncio.run(service.refresh())
    assert service.enabled("feature.room.enabled") is True


def test_a_value_of_the_wrong_type_is_ignored() -> None:
    source = MemoryConfigSource()
    service, _ = started(source)
    source.values["feature.ai.enabled"] = "yes"
    asyncio.run(service.refresh())
    assert service.enabled("feature.ai.enabled") is False
    with pytest.raises(KeyError, match="not a flag"):
        service.enabled("api.page.max_size")


@pytest.fixture
def client() -> TestClient:
    app = create_app(SETTINGS)

    @app.get("/test/ai")
    async def ai(_: Annotated[None, Depends(require_feature("feature.ai.enabled"))]) -> str:
        return "on"

    return TestClient(app)


def test_disabled_feature_returns_403_feature_disabled(client: TestClient) -> None:
    with client:
        assert client.get("/test/ai").status_code == 200
        client.app.state.config._source.values["feature.ai.enabled"] = False  # type: ignore[attr-defined]
        asyncio.run(client.app.state.config.refresh())  # type: ignore[attr-defined]
        response = client.get("/test/ai")
    assert (response.status_code, response.json()["error"]["code"]) == (403, "FEATURE_DISABLED")


def test_get_config_returns_flags_with_etag_and_304(client: TestClient) -> None:
    with client:
        first = client.get("/api/v1/config")
        again = client.get("/api/v1/config", headers={"If-None-Match": first.headers["ETag"]})
    assert first.status_code == 200 and first.json()["flags"]["feature.ai.enabled"] is True
    assert "feature.chat.typing.enabled" not in first.json()["flags"]  # [V1]: no flag
    assert (again.status_code, again.content) == (304, b"")
