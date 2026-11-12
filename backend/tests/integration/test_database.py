from pydantic import SecretStr

from app.core.settings import Settings
from app.main import create_app

from .conftest import client_for


def test_readyz_reports_ready_when_the_database_answers(fresh_database: str) -> None:
    app = create_app(Settings(app_env="ci", database_url=SecretStr(fresh_database)))
    with client_for(app) as client:
        response = client.get("/readyz")
    assert (response.status_code, response.json()) == (200, {"status": "ready"})


def test_readyz_reports_unavailable_when_the_database_is_down() -> None:
    unreachable = (
        "postgresql+psycopg://postgres@127.0.0.1:1/none?connect_timeout=2"  # nothing on port 1
    )
    app = create_app(Settings(app_env="ci", database_url=SecretStr(unreachable)))
    with client_for(app) as client:
        response = client.get("/readyz")
    assert (response.status_code, response.json()["error"]["code"]) == (503, "SERVICE_UNAVAILABLE")
