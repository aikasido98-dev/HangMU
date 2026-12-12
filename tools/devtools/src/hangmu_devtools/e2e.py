"""``hangmu-dev e2e`` (just e2e): the fan web end to end on throw-away services (spec 30 §30.3).

On free local ports it starts a PostgreSQL cluster in a temporary folder (initdb, as the
integration tests do), applies the migrations, then starts the SMS sink, the API and a production
build of fan-web on http://localhost:3100, the one origin its BFF accepts (ADR-013 item 2). It
publishes what an operator publishes before launch (the three legal documents, as fictional text)
and one beta invite, then runs Playwright on the machine's Chrome at a laptop and a phone size
and on WebKit at an iPhone size (fan-web/playwright.config.ts; Playwright downloads WebKit once).

WebKit keeps no ``Secure`` cookie on http://localhost, and the BFF's cookies are all ``__Host-``
(HM-SEC-506), as on a phone in production. Its project therefore opens https://localhost:3443: a
second server of the same build, whose origin is that address, behind a TLS front with a
certificate made for this run.

The admin web (web/) runs on http://localhost:3000, the origin the API takes as its WebAuthn
relying party in ci, with a BFF key made for the run; ``hangmu-admin bootstrap`` invites the two
first super_admin (19 S13) and the first invite goes to the admin journey, where Chrome's virtual
authenticator plays the security key. Whatever happens, every service stops and the cluster is
deleted; the logs stay in reports/e2e/.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import os
import re
import secrets
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import uuid
from collections.abc import Iterator, Sequence
from contextlib import ExitStack, contextmanager
from pathlib import Path
from typing import IO

from .tls import certificate, tls_front
from .toolchain import pnpm, postgres

ROOT = Path(__file__).resolve().parents[4]
LOGS = ROOT / "reports" / "e2e"
WEB_PORT = 3100  # the origin of fan-web/.env.example: its BFF refuses writes from any other
SECURE_WEB_PORT, SECURE_PORT = 3101, 3443  # the second server, and its HTTPS front
ADMIN_PORT = 3000  # the origin of web/.env.example and the API's ADMIN_ORIGIN in ci
INVITE = "E2E-SMOKE"  # a fictional beta invite (beta.invite_only)
STARTUP_SECONDS = 180.0
WEB = ("--filter", "@hangmu/fan-web")
ADMIN = ("--filter", "@hangmu/web")
# Fictional staff for hangmu-admin bootstrap: two super_admin and the sealed break-glass account
STAFF = (
    ("--admin", "e2e.quantri@example.test:Quản Trị Thử"),
    ("--admin", "e2e.quantri2@example.test:Quản Trị Hai"),
    ("--break-glass", "e2e.khancap@example.test:Khẩn Cấp Thử"),
)
_INVITE_LINE = re.compile(r"/activate/(\S+)\s+code\s+(\S+)")
# Settings the API must not take from the shell running the harness (.env.example)
UNSET = (
    "REDIS_URL",
    "CURSOR_KEYS",
    "FIELD_ENCRYPTION_KEYS",
    "OTP_HASH_PEPPER",
    "AUTH_SIGNING_KEY_FILE",
    "AUTH_SIGNING_KEY_ID",
    "ADMIN_BFF_KEY",
    "OTEL_EXPORTER_OTLP_ENDPOINT",
    "SENTRY_DSN",
)
SEED = """\
INSERT INTO legal_documents (id, doc_type, version_major, version_minor, content_md, content_hash,
  effective_at, created_at)
SELECT gen_random_uuid(), doc, 1, 0, '# ' || doc || E'\\n\\nVăn bản giả lập cho kiểm thử.',
  md5(doc), now() - interval '1 day', now()
FROM unnest(ARRAY['terms', 'community_standards', 'privacy']) AS doc;
INSERT INTO beta_invites (id, code_hash, max_uses, created_at)
VALUES (gen_random_uuid(), :'invite', 10, now());
"""


class ServiceError(RuntimeError):
    pass


def invite_hash(phone_key: str, code: str) -> str:
    """How the API keeps a beta invite code (``Otp.invite_hash``; a test keeps the two equal)."""
    message = f"invite\0{code.strip().upper()}".encode()
    return hmac.new(phone_key.encode(), message, hashlib.sha256).hexdigest()


def api_env(database: str, phone_key: str, sink_url: str, admin_key: str) -> dict[str, str]:
    """The API and the migrations: ci keys, no Redis, SMS through the sink, the admin's BFF key
    and its WebAuthn relying party (DEC-067 items 3, 4)."""
    return {
        **os.environ,
        **dict.fromkeys(UNSET, ""),  # empty means unset (Settings.env_ignore_empty)
        "APP_ENV": "ci",
        "PYTHONUTF8": "1",
        "DATABASE_URL": database,
        "PHONE_HMAC_KEY": phone_key,
        "SMS_PROVIDER": "sink",
        "SMS_SINK_URL": sink_url,
        "ADMIN_BFF_KEY": admin_key,
        "ADMIN_RP_ID": "localhost",
        "ADMIN_ORIGIN": f"http://localhost:{ADMIN_PORT}",
    }


def admin_env(api_url: str, admin_key: str, session_key: str) -> dict[str, str]:
    """The admin web's BFF (web/.env.example)."""
    return {
        **os.environ,
        "HM_ENVIRONMENT": "ci",
        "HM_API_URL": api_url,
        "HM_ADMIN_ORIGIN": f"http://localhost:{ADMIN_PORT}",
        "HM_BFF_KEY": admin_key,
        "HM_SESSION_KEY": session_key,
        "NEXT_TELEMETRY_DISABLED": "1",
    }


def invite_of(printed: str) -> tuple[str, str]:
    """The token and code of the first invite ``hangmu-admin bootstrap`` printed."""
    found = _INVITE_LINE.search(printed)
    if found is None:
        raise ServiceError("hangmu-admin bootstrap printed no invite: see its output above")
    return found.group(1), found.group(2)


def web_env(api_url: str, session_key: str, origin: str) -> dict[str, str]:
    """fan-web's BFF (fan-web/.env.example); ``origin`` is the address the browser opens."""
    return {
        **os.environ,
        "HM_ENVIRONMENT": "ci",
        "HM_API_URL": api_url,
        "HM_FAN_ORIGIN": origin,
        "HM_SESSION_KEY": session_key,
        "NEXT_TELEMETRY_DISABLED": "1",
    }


def _free_ports(count: int) -> list[int]:
    sockets = [socket.socket() for _ in range(count)]
    try:
        for sock in sockets:  # held together, so no two answers are the same port
            sock.bind(("127.0.0.1", 0))
        return [int(sock.getsockname()[1]) for sock in sockets]
    finally:
        for sock in sockets:
            sock.close()


def _taken(port: int) -> bool:
    with socket.socket() as sock:
        return sock.connect_ex(("127.0.0.1", port)) == 0


def _run(*cmd: str | Path, env: dict[str, str] | None = None, log: IO[bytes] | None = None) -> None:
    print("$", " ".join(str(c) for c in cmd), flush=True)
    subprocess.run([str(c) for c in cmd], cwd=ROOT, env=env, check=True, stdout=log, stderr=log)


@contextmanager
def _postgres() -> Iterator[int]:
    """A cluster in the temp folder, deleted afterwards; yields its port."""
    bin_dir = postgres()
    # Not mkdtemp(): initdb, run elevated on Windows, cannot open its owner-only folder
    # (backend/tests/integration/conftest.py).
    data = Path(tempfile.gettempdir()) / f"hangmu-e2e-{uuid.uuid4().hex[:12]}"
    data.mkdir()
    (port,) = _free_ports(1)
    # Server output goes to its own log: `pg_ctl start` must not hold our pipes (conftest.py).
    with (LOGS / "postgres-setup.log").open("ab") as log:
        try:
            initdb = ("-U", "postgres", "--auth=trust", "-E", "UTF8", "--locale=C")
            _run(bin_dir / "initdb", "-D", data, *initdb, log=log)
            options = f"-p {port} -c listen_addresses=127.0.0.1"
            server_log = LOGS / "postgres.log"
            _run(
                bin_dir / "pg_ctl",
                "-D",
                data,
                "-l",
                server_log,
                "-w",
                "-o",
                options,
                "start",
                log=log,
            )
            yield port
        finally:
            stop = [str(bin_dir / "pg_ctl"), "-D", str(data), "-m", "fast", "-w", "stop"]
            subprocess.run(stop, check=False, stdout=log, stderr=log)
            shutil.rmtree(data, ignore_errors=True)


def _seed(port: int, phone_key: str) -> None:
    script = LOGS / "seed.sql"
    script.write_text(SEED, encoding="utf-8")
    psql = (postgres() / "psql", "-h", "127.0.0.1", "-p", str(port), "-U", "postgres")
    env = {**os.environ, "PGCLIENTENCODING": "UTF8"}
    invite = f"invite={invite_hash(phone_key, INVITE)}"
    _run(*psql, "-d", "postgres", "-v", "ON_ERROR_STOP=1", "-v", invite, "-f", script, env=env)


def _spawn(
    cmd: Sequence[str | Path], env: dict[str, str], log: IO[bytes]
) -> subprocess.Popen[bytes]:
    args = [str(c) for c in cmd]
    if sys.platform == "win32":  # an else, not a fall-through: mypy skips the other platform
        group = subprocess.CREATE_NEW_PROCESS_GROUP
        process = subprocess.Popen(
            args, cwd=ROOT, env=env, stdout=log, stderr=log, creationflags=group
        )
    else:
        process = subprocess.Popen(
            args, cwd=ROOT, env=env, stdout=log, stderr=log, start_new_session=True
        )
    return process


def _stop(process: subprocess.Popen[bytes]) -> None:
    """Stop a service and its children: pnpm starts node, which starts workers."""
    if process.poll() is not None:
        return
    if sys.platform == "win32":
        kill = ["taskkill", "/T", "/F", "/PID", str(process.pid)]
        subprocess.run(kill, check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        os.killpg(process.pid, signal.SIGTERM)
    try:
        process.wait(timeout=15)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait()


def _wait(name: str, url: str, process: subprocess.Popen[bytes]) -> None:
    deadline = time.monotonic() + STARTUP_SECONDS
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise ServiceError(f"{name} stopped while starting: see reports/e2e/{name}.log")
        try:
            with urllib.request.urlopen(url, timeout=5) as answer:
                if answer.status < 500:
                    return
        except urllib.error.HTTPError as answer:
            if answer.code < 500:
                return
        except OSError:
            pass  # not listening yet
        time.sleep(0.5)
    raise ServiceError(f"{name} did not answer {url} in {STARTUP_SECONDS:.0f} s")


@contextmanager
def _service(
    name: str, cmd: Sequence[str | Path], env: dict[str, str], ready: str
) -> Iterator[None]:
    with (LOGS / f"{name}.log").open("wb") as log:
        process = _spawn(cmd, env, log)
        try:
            _wait(name, ready, process)
            yield
        finally:
            _stop(process)


def e2e(playwright_args: Sequence[str]) -> int:
    tool = pnpm()
    ports = (WEB_PORT, SECURE_WEB_PORT, SECURE_PORT, ADMIN_PORT)
    if taken := [port for port in ports if _taken(port)]:
        print(f"Ports in use (pnpm dev of a web?): {taken}; stop them first.", file=sys.stderr)
        return 2
    shutil.rmtree(LOGS, ignore_errors=True)
    LOGS.mkdir(parents=True)
    phone_key = secrets.token_hex(32)
    session_key = base64.b64encode(os.urandom(32)).decode()
    sink_port, api_port = _free_ports(2)
    sink_url, api_url = f"http://127.0.0.1:{sink_port}", f"http://127.0.0.1:{api_port}"
    origin, secure = f"http://localhost:{WEB_PORT}", f"https://localhost:{SECURE_PORT}"
    web = web_env(api_url, session_key, origin)
    admin_key = secrets.token_urlsafe(32)
    admin = admin_env(api_url, admin_key, base64.b64encode(os.urandom(32)).decode())
    _run(tool, "install", "--frozen-lockfile")
    _run(tool, *WEB, "exec", "playwright", "install", "webkit")
    _run(tool, *WEB, "build", env=web)
    _run(tool, *ADMIN, "build", env=admin)
    with ExitStack() as stack:
        pg_port = stack.enter_context(_postgres())
        database = f"postgresql+psycopg://postgres@127.0.0.1:{pg_port}/postgres"
        api = api_env(database, phone_key, sink_url, admin_key)
        alembic = (sys.executable, "-m", "alembic", "-c", "backend/alembic.ini")
        _run(*alembic, "-x", f"url={database}", "upgrade", "head", env=api)
        _seed(pg_port, phone_key)
        cli = (sys.executable, "-c", "from app.modules.admin.cli import main; main()", "bootstrap")
        boot = [str(part) for part in (*cli, *(word for pair in STAFF for word in pair))]
        printed = subprocess.run(
            boot, cwd=ROOT, env=api, check=True, capture_output=True, text=True
        )
        token, code = invite_of(printed.stdout)
        uvicorn = (sys.executable, "-m", "uvicorn", "--host", "127.0.0.1", "--factory")
        sink = (*uvicorn, "--port", str(sink_port), "hangmu_test_sinks.app:create_app")
        stack.enter_context(_service("sms-sink", sink, api, f"{sink_url}/test/sms/messages"))
        # psycopg's async driver needs a selector event loop on Windows
        app = (*uvicorn, "--port", str(api_port), "--loop", "asyncio:SelectorEventLoop")
        stack.enter_context(
            _service("api", (*app, "app.main:create_app"), api, f"{api_url}/healthz")
        )
        stack.enter_context(_service("fan-web", (tool, *WEB, "start"), web, f"{origin}/welcome"))
        second = (tool, *WEB, "exec", "next", "start", "--port", str(SECURE_WEB_PORT))
        plain = f"http://localhost:{SECURE_WEB_PORT}/welcome"
        https = web_env(api_url, session_key, secure)
        stack.enter_context(_service("fan-web-https", second, https, plain))
        stack.enter_context(tls_front(SECURE_PORT, SECURE_WEB_PORT, *certificate(LOGS)))
        portal = f"http://localhost:{ADMIN_PORT}"
        admin_web = (tool, *ADMIN, "exec", "next", "start", "--port", str(ADMIN_PORT))
        stack.enter_context(_service("admin-web", admin_web, admin, f"{portal}/sign-in"))
        tests = {
            **os.environ,
            "E2E_BASE_URL": origin,
            "E2E_SECURE_URL": secure,
            "E2E_ADMIN_URL": portal,
            "E2E_ADMIN_TOKEN": token,
            "E2E_ADMIN_CODE": code,
            "E2E_SMS_URL": sink_url,
            "E2E_INVITE": INVITE,
        }
        playwright = [str(tool), *WEB, "exec", "playwright", "test", *playwright_args]
        print("$", " ".join(playwright), flush=True)
        return subprocess.run(playwright, cwd=ROOT, env=tests, check=False).returncode
