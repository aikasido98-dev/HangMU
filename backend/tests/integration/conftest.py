"""PostgreSQL for integration tests (spec 30 §30.4).

Server lookup: ``TEST_DATABASE_URL`` (CI service) → a throw-away cluster from local binaries
(``PG_BIN``, ``PATH``, ``~/.local/opt/pg*/pgsql/bin``). Redis comes only from ``TEST_REDIS_URL``.
Without a server the tests are skipped, unless ``REQUIRE_INTEGRATION=1`` (set in CI) turns the skip
into a failure.
"""

from __future__ import annotations

import argparse
import asyncio
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import uuid
from collections.abc import Iterator
from pathlib import Path
from typing import NoReturn

import pytest
from alembic import command
from alembic.config import Config
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text

BACKEND = Path(__file__).resolve().parents[2]
os.environ.setdefault("APP_ENV", "ci")


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    here = Path(__file__).parent
    for item in items:
        if here in Path(str(item.fspath)).parents:
            item.add_marker(pytest.mark.integration)


def _pg_bin() -> Path | None:
    exe = "pg_ctl.exe" if os.name == "nt" else "pg_ctl"
    candidates = [Path(os.environ["PG_BIN"])] if os.environ.get("PG_BIN") else []
    if found := shutil.which("pg_ctl"):
        candidates.append(Path(found).parent)
    candidates += sorted(Path.home().glob(".local/opt/pg*/pgsql/bin"), reverse=True)
    return next((c for c in candidates if (c / exe).exists()), None)


def _free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _run(*cmd: str | Path, check: bool = True, capture: bool = True) -> None:
    # `pg_ctl start` leaves the server running; if it inherited our pipes, run() would wait for
    # their EOF forever (seen on Windows). Server output goes to server.log instead.
    stream = subprocess.PIPE if capture else subprocess.DEVNULL
    subprocess.run([str(part) for part in cmd], check=check, stdout=stream, stderr=stream)


def _unavailable(reason: str) -> NoReturn:
    if os.environ.get("REQUIRE_INTEGRATION") == "1":
        pytest.fail(reason)
    pytest.skip(reason)


@pytest.fixture(scope="session")
def server_url() -> Iterator[str]:
    """Superuser URL of a PostgreSQL server on which tests create their own databases."""
    if url := os.environ.get("TEST_DATABASE_URL"):
        yield url
        return
    bin_dir = _pg_bin()
    if bin_dir is None:
        _unavailable("no PostgreSQL: set TEST_DATABASE_URL or PG_BIN")
    # Not mkdtemp(): since Python 3.13 its 0o700 directory is owner-only on Windows, and initdb,
    # which drops Administrators from its token when run elevated, can no longer open it.
    data = Path(tempfile.gettempdir()) / f"hangmu-pg-{uuid.uuid4().hex[:12]}"
    data.mkdir()
    port = _free_port()
    _run(
        bin_dir / "initdb", "-D", data, "-U", "postgres", "--auth=trust", "-E", "UTF8", "--locale=C"
    )
    _run(
        bin_dir / "pg_ctl",
        "-D",
        data,
        "-l",
        data / "server.log",
        "-w",
        "-o",
        f"-p {port} -c listen_addresses=127.0.0.1",
        "start",
        capture=False,
    )
    try:
        yield f"postgresql+psycopg://postgres@127.0.0.1:{port}/postgres"
    finally:
        _run(bin_dir / "pg_ctl", "-D", data, "-m", "fast", "-w", "stop", check=False, capture=False)
        shutil.rmtree(data, ignore_errors=True)


@pytest.fixture(scope="session")
def redis_url() -> str:
    """A Redis server (spec 03 §3.9: Redis 7.2) whose ``rl:test:*`` keys tests may use."""
    url = os.environ.get("TEST_REDIS_URL")
    if not url:
        _unavailable("no Redis: set TEST_REDIS_URL")
    return str(url)


@pytest.fixture
def fresh_database(server_url: str) -> Iterator[str]:
    """A new empty database for one test, dropped afterwards."""
    name = f"t_{uuid.uuid4().hex[:12]}"
    admin = create_engine(server_url, isolation_level="AUTOCOMMIT")
    with admin.connect() as conn:
        conn.execute(text(f'CREATE DATABASE "{name}"'))
    try:
        yield server_url.rsplit("/", 1)[0] + "/" + name
    finally:
        with admin.connect() as conn:
            conn.execute(text(f'DROP DATABASE "{name}" WITH (FORCE)'))
        admin.dispose()


def alembic(url: str, *args: str) -> None:
    """Run ``alembic <args>`` against ``url`` (e.g. ``alembic(url, "upgrade", "head")``)."""
    config = Config(str(BACKEND / "alembic.ini"))
    config.cmd_opts = argparse.Namespace(x=[f"url={url}"])
    verb, *rest = args
    getattr(command, verb)(config, *rest)


def client_for(app: FastAPI) -> TestClient:
    """TestClient whose event loop psycopg can use: Windows needs a selector loop."""
    options = {"loop_factory": asyncio.SelectorEventLoop} if sys.platform == "win32" else {}
    return TestClient(app, backend_options=options)
