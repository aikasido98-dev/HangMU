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

    @app.get("/api/v1/test/ping")
    async def ping() -> str:
        return "pong"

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


def test_get_config_sends_the_limits_apps_must_not_hard_code(client: TestClient) -> None:
    with client:
        values = client.get("/api/v1/config").json()["values"]
    assert values["prof.nickname.min_chars"] == 3 and values["prof.bio.max_chars"] == 160
    assert (
        values["prof.favorite_text.max_chars"] == 50 and values["prof.fan_since.min_year"] == 1900
    )
    assert values["prof.follow.max_following"] == 5000
    assert values["media.avatar.preset_ids"][:2] == ["avatar-01", "avatar-02"]
    assert values["ui.loading.slow_notice_seconds"] == 8  # HM-UX-002
    assert values["auth.otp.length"] == 6  # the code field of the web (CR-295)
    assert values["deeplink.pending_route_ttl_minutes"] == 30  # HM-NAV-007
    assert "auth.otp.max_attempts" not in values  # only keys marked `client: true`


def test_version_policy_forces_an_update_below_the_minimum(client: TestClient) -> None:
    """10 §10.6, NAV-03, DEC-062."""
    source = client.app.state.config._source  # type: ignore[attr-defined]
    url = "/api/v1/app/version-policy"
    with client:
        source.values |= {"app.min_supported_version.ios": "1.4", "app.latest_version.ios": "1.6.2"}
        asyncio.run(client.app.state.config.refresh())  # type: ignore[attr-defined]
        answers = {
            version: client.get(url, params={"platform": "ios", "app_version": version}).json()
            for version in ("1.3.9", "1.4.0+77", "1.10")
        }
        android = client.get(url, params={"platform": "android", "app_version": "1.0.0"})
        web = client.get(url, params={"platform": "web", "app_version": "1.0.0"})  # CR-295
        bad = client.get(url, params={"platform": "ios", "app_version": "v1.4"})
        source.values["app.min_supported_version.ios"] = "latest"
        asyncio.run(client.app.state.config.refresh())  # type: ignore[attr-defined]
        broken = client.get(url, params={"platform": "ios", "app_version": "0.1"})
    assert {v: a["force_update"] for v, a in answers.items()} == {
        "1.3.9": True,
        "1.4.0+77": False,
        "1.10": False,
    }
    assert answers["1.3.9"] | {"force_update": None} == {
        "min_supported": "1.4",
        "latest": "1.6.2",
        "force_update": None,
    }
    assert android.json() == {"min_supported": "1.0.0", "latest": "1.0.0", "force_update": False}
    assert web.json() == {"min_supported": "1.0.0", "latest": "1.0.0", "force_update": False}
    assert (bad.status_code, bad.json()["error"]["code"]) == (422, "VALIDATION_FAILED")
    assert broken.json()["force_update"] is False


def test_hm_api_207_an_app_below_the_minimum_gets_426(client: TestClient) -> None:
    source = client.app.state.config._source  # type: ignore[attr-defined]
    old = {"X-Platform": "android", "X-App-Version": "1.9.9"}
    with client:
        source.values["app.min_supported_version.android"] = "2.0"
        source.values["app.min_supported_version.web"] = "2.0"
        asyncio.run(client.app.state.config.refresh())  # type: ignore[attr-defined]
        refused = client.get("/api/v1/test/ping", headers=old)
        stale_web = client.get("/api/v1/test/ping", headers=old | {"X-Platform": "web"})
        allowed = [
            client.get(
                "/api/v1/app/version-policy?platform=android&app_version=1.9.9", headers=old
            ),
            client.get("/api/v1/config", headers=old),
            client.get("/api/v1/test/ping", headers=old | {"X-App-Version": "2.0.0"}),
            client.get("/api/v1/test/ping", headers=old | {"X-Platform": "ios"}),
            client.get("/api/v1/test/ping"),  # admin web and tools send no X-Platform
        ]
    assert (refused.status_code, refused.json()["error"]["code"]) == (
        426,
        "APP_VERSION_UNSUPPORTED",
    )
    assert refused.json()["error"]["details"] == {"min_supported": "2.0"}
    assert stale_web.status_code == 426  # an installed web app on an old build reloads
    assert [response.status_code for response in allowed] == [200] * 5
