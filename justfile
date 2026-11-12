# Hang MU task runner (P-L §L.4, AGENTS.md). Works on Windows (PowerShell), macOS and Linux:
# recipes stay single commands; logic lives in Python tools.
set windows-shell := ["powershell.exe", "-NoLogo", "-NoProfile", "-Command"]

export PYTHONUTF8 := "1"

# List recipes
default:
    @just --list

# Install Python dependencies of the uv workspace (backend, tools)
setup:
    uv sync --all-packages --locked

# Lint and format check
lint:
    uv run ruff check .
    uv run ruff format --check .

# Static type check (mypy strict)
typecheck:
    uv run mypy

# Unit tests (no external services)
test-unit:
    uv run pytest -m "not integration"

# Integration tests on PostgreSQL (CI sets TEST_DATABASE_URL and REQUIRE_INTEGRATION=1)
test-int:
    uv run pytest -m integration

# Apply database migrations (needs DATABASE_URL)
migrate:
    uv run alembic -c backend/alembic.ini upgrade head

# Regenerate Requirement Register, coverage report and decision log from docs/spec/v3
register:
    uv run hangmu-trace register

# Traceability gate (spec 30 §30.8): generated Register must match the spec
trace:
    uv run hangmu-trace register --check

# Every PR gate implemented so far (spec 03 §3.9)
check: lint typecheck test-unit test-int trace
