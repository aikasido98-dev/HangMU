"""The local environment files agree with the settings and the spec (spec 03 §3.9, P-L §L.4).

Docker is not needed: CI builds the image and validates compose.yaml in the `image` job.
"""

from pathlib import Path
from typing import Any

import yaml

from app.core.settings import Settings

ROOT = Path(__file__).resolve().parents[3]
COMPOSE: dict[str, Any] = yaml.safe_load((ROOT / "compose.yaml").read_text(encoding="utf-8"))
SETTING_KEYS = {name.upper() for name in Settings.model_fields} - {"CONFIG_DIR"}  # image sets it


def env_example() -> dict[str, str]:
    lines = (ROOT / ".env.example").read_text(encoding="utf-8").splitlines()
    pairs = (line.split("=", 1) for line in lines if line.strip() and not line.startswith("#"))
    return {key.strip(): value.strip() for key, value in pairs}


def test_env_example_lists_every_setting_and_nothing_else() -> None:
    assert set(env_example()) == SETTING_KEYS


def test_env_example_starts_a_local_app_against_compose() -> None:
    values = {key.lower(): value for key, value in env_example().items() if value}
    settings = Settings.model_validate(values)
    assert settings.app_env == "local"
    assert settings.database_url is not None and "@localhost:5432/" in str(
        settings.database_url.get_secret_value()
    )
    assert settings.sentry_dsn is None  # Sentry stays off until the DPIA (20_PRIV)


def test_compose_runs_the_spec_data_services_on_loopback() -> None:
    services = COMPOSE["services"]
    assert services["postgres"]["image"] == "pgvector/pgvector:pg17"  # DEC-023
    assert services["redis"]["image"].startswith("redis:7.2")  # spec 03 §3.9
    assert all("healthcheck" in services[name] for name in ("postgres", "redis"))
    for name, service in services.items():
        assert all(str(port).startswith("127.0.0.1:") for port in service.get("ports", [])), name


def test_compose_app_containers_share_one_backend_image() -> None:
    environment = COMPOSE["x-backend"]["environment"]
    assert environment["APP_ENV"] == "local"
    assert "@postgres:5432/" in environment["DATABASE_URL"]
    assert environment["REDIS_URL"].startswith("redis://redis:")
    assert set(environment) <= SETTING_KEYS
    for name in ("migrate", "api", "worker", "scheduler"):
        service = COMPOSE["services"][name]
        assert (service["image"], service["profiles"]) == ("hangmu-backend:local", ["app"]), name


def test_image_runs_as_non_root_on_the_pinned_python() -> None:
    dockerfile = (ROOT / "backend/Dockerfile").read_text(encoding="utf-8")
    python = (ROOT / ".python-version").read_text(encoding="utf-8").strip()
    bases = [line.split()[1] for line in dockerfile.splitlines() if line.startswith("FROM python:")]
    assert bases and all(base.startswith(f"python:{python}-") for base in bases)
    assert "\nUSER 10001\n" in dockerfile
    assert "CONFIG_DIR=/srv/config" in dockerfile  # registry.yaml travels with the image
