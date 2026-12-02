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

# Start PostgreSQL and Redis (docker compose); the app then runs natively
up:
    docker compose up --detach --wait postgres redis

# As `up`, plus Grafana with an OTel Collector on http://localhost:3000 (OTLP on :4318)
up-obs:
    docker compose --profile obs up --detach --wait postgres redis otel

# Stop every local service; data stays in the postgres-data volume
down:
    docker compose --profile app --profile obs down

# Stop every local service and delete its data
reset:
    docker compose --profile app --profile obs down --volumes

# Native runs below read .env (copy .env.example); tests never do, so they stay hermetic.

# API with reload on http://localhost:8000 (needs `just up` and `just migrate`)
api:
    uv run --env-file .env uvicorn app.main:create_app --factory --reload --port 8000

# Outbox worker
worker:
    uv run --env-file .env python -m app.workers worker

# Scheduler (one leader at a time)
scheduler:
    uv run --env-file .env python -m app.workers scheduler

# SMS sink on http://localhost:8025 (two fake aggregators, OTP read-back; spec 30 §30.3)
sinks:
    uv run uvicorn hangmu_test_sinks.app:create_app --factory --port 8025

# Apply database migrations to the database of .env
migrate:
    uv run --env-file .env alembic -c backend/alembic.ini upgrade head

# Regenerate Requirement Register, coverage report and decision log from docs/spec/v3
register:
    uv run hangmu-trace register

# Traceability gate (spec 30 §30.8): generated Register must match the spec
trace:
    uv run hangmu-trace register --check

# Regenerate the TypeScript client from contracts/openapi (needs pnpm; packages/ is never edited by hand)
gen:
    uv run hangmu-dev gen

# The committed TypeScript client matches contracts/openapi (needs pnpm)
check-client:
    uv run hangmu-dev gen --check

# Web gate: install from the lockfile, then lint, typecheck and test every Node package (ADR-007, ADR-013)
check-web:
    uv run hangmu-dev web-check

# The fan web end to end: throw-away PostgreSQL, SMS sink, API and a production build of fan-web,
# then Playwright on the installed Chrome at laptop and phone sizes; logs in reports/e2e/.
# Needs the PostgreSQL binaries (PG_BIN) and Chrome. Arguments go to `playwright test`.
e2e *ARGS:
    uv run hangmu-dev e2e -- {{ARGS}}

# Every PR gate implemented so far (spec 03 §3.9)
check: lint typecheck test-unit test-int trace check-client check-web
