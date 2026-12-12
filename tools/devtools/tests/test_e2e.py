"""hangmu-dev e2e: what the harness gives the API and the web (spec 30 §30.3, ADR-013)."""

from pathlib import Path

import pytest

from app.core.crypto import KeyedHash
from hangmu_devtools import e2e, toolchain

KEY = "e2e-test-only-phone-hmac-key-000000000000"


def test_the_invite_is_kept_as_the_api_looks_it_up() -> None:
    # The API's Otp.invite_hash: the phone key, purpose "invite", trimmed and upper-case.
    expected = KeyedHash(KEY.encode()).digest("invite", "E2E-SMOKE")
    assert e2e.invite_hash(KEY, " e2e-smoke ") == expected


def test_the_api_never_takes_redis_or_keys_from_the_shell(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("REDIS_URL", "redis://somewhere:6379/0")
    monkeypatch.setenv("APP_ENV", "staging")
    database = "postgresql+psycopg://x@127.0.0.1:1/postgres"
    env = e2e.api_env(database, KEY, "http://127.0.0.1:2", "bff-key")
    assert env["REDIS_URL"] == ""  # empty is unset for Settings
    assert env["APP_ENV"] == "ci"
    assert env["SMS_PROVIDER"] == "sink"
    assert env["SMS_SINK_URL"] == "http://127.0.0.1:2"
    # the admin web and the API share the BFF key; the relying party is the admin's origin
    assert env["ADMIN_BFF_KEY"] == e2e.admin_env("http://a", "bff-key", "s")["HM_BFF_KEY"]
    assert env["ADMIN_ORIGIN"] == f"http://localhost:{e2e.ADMIN_PORT}"


def test_the_admin_journey_gets_the_first_invite_bootstrap_printed() -> None:
    printed = (
        "e2e.quantri@example.test  http://localhost:3000/activate/tok_one-1  code AB12CD34\n"
        "e2e.quantri2@example.test  http://localhost:3000/activate/tok_two  code ZZ99YY88\n"
    )
    assert e2e.invite_of(printed) == ("tok_one-1", "AB12CD34")
    with pytest.raises(e2e.ServiceError):
        e2e.invite_of("staff already exist: bootstrap refuses to run")


def test_each_web_server_accepts_the_origin_its_browser_opens() -> None:
    env = e2e.web_env("http://127.0.0.1:2", "a2V5", "https://localhost:3443")
    assert env["HM_FAN_ORIGIN"] == "https://localhost:3443"
    assert env["HM_API_URL"] == "http://127.0.0.1:2"


def test_missing_postgres_binaries_are_reported(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.delenv("PG_BIN", raising=False)
    monkeypatch.setattr(toolchain.shutil, "which", lambda _name: None)
    monkeypatch.setattr(toolchain.Path, "home", lambda: tmp_path)
    with pytest.raises(toolchain.ToolMissingError, match="PG_BIN"):
        toolchain.postgres()
