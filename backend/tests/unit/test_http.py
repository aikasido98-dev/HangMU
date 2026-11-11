import uuid
from typing import Any

import pytest
from fastapi.testclient import TestClient
from httpx2 import Response
from pydantic import BaseModel, Field

from app.core.errors import AppError, CoreError
from app.core.settings import Settings
from app.main import create_app


class Payload(BaseModel):
    nickname: str = Field(min_length=3)


@pytest.fixture
def client() -> TestClient:
    app = create_app(Settings(app_env="ci"))

    @app.post("/test/echo")
    async def echo(body: Payload) -> dict[str, str]:
        return {"nickname": body.nickname}

    @app.get("/test/disabled")
    async def disabled() -> None:
        raise AppError(CoreError.FEATURE_DISABLED, "feature is off")

    @app.get("/test/boom")
    async def boom() -> None:
        raise RuntimeError("leaked 0912345678")

    return TestClient(app)


def _error(response: Response) -> dict[str, Any]:
    body: dict[str, Any] = response.json()["error"]
    assert body["request_id"] == response.headers["X-Request-Id"]
    return body


def test_app_error_uses_the_envelope(client: TestClient) -> None:
    response = client.get("/test/disabled")
    assert response.status_code == 403
    error = _error(response)
    assert (error["code"], error["details"]) == ("FEATURE_DISABLED", None)


def test_validation_error_lists_fields_without_values(client: TestClient) -> None:
    response = client.post("/test/echo", json={"nickname": "ab"})
    assert response.status_code == 422
    error = _error(response)
    assert error["code"] == "VALIDATION_FAILED"
    assert error["details"] == {"fields": [{"field": "nickname", "code": "TOO_SHORT"}]}
    assert '"ab"' not in response.text


def test_malformed_json_is_bad_request(client: TestClient) -> None:
    response = client.post("/test/echo", content=b"{", headers={"content-type": "application/json"})
    assert (response.status_code, _error(response)["code"]) == (400, "BAD_REQUEST")


def test_unknown_route_and_method_return_not_found(client: TestClient) -> None:
    for response in (client.get("/nope"), client.delete("/test/disabled")):
        assert (response.status_code, _error(response)["code"]) == (404, "NOT_FOUND")


def test_unhandled_error_returns_generic_500(client: TestClient) -> None:
    response = client.get("/test/boom")
    assert (response.status_code, _error(response)["code"]) == (500, "INTERNAL_ERROR")
    assert "0912345678" not in response.text


def test_request_id_is_a_fresh_uuid7(client: TestClient) -> None:
    ids = {client.get("/healthz").headers["X-Request-Id"] for _ in range(3)}
    assert len(ids) == 3
    assert all(uuid.UUID(i).version == 7 for i in ids)
