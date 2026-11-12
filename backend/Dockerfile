# Backend image: api, worker, scheduler and migrations from one build (spec 03 §3.1, P-L ADR-009).
# Multi-stage, non-root, dependencies exactly as in uv.lock. Build from the repository root:
#   docker build -f backend/Dockerfile -t hangmu-backend .
# Commands: default `api`; `python -m app.workers worker|scheduler`;
#   `alembic -c backend/alembic.ini upgrade head` (run before a new version starts).

FROM ghcr.io/astral-sh/uv:0.13 AS uv

FROM python:3.14-slim-trixie AS build
COPY --from=uv /uv /bin/uv
# The venv lives at its final path: console scripts (uvicorn, alembic) keep absolute shebangs.
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never \
    UV_PROJECT_ENVIRONMENT=/srv/.venv
WORKDIR /src
# Dependencies first, so source edits keep this layer cached.
COPY pyproject.toml uv.lock ./
COPY backend/pyproject.toml backend/
COPY tools/trace/pyproject.toml tools/trace/
RUN uv sync --locked --no-dev --package hangmu-backend --no-install-workspace
COPY backend/app backend/app
RUN uv sync --locked --no-dev --package hangmu-backend --no-editable

FROM python:3.14-slim-trixie
RUN useradd --uid 10001 --no-create-home --shell /usr/sbin/nologin hangmu
WORKDIR /srv
COPY --from=build /srv/.venv /srv/.venv
COPY backend/alembic.ini backend/alembic.ini
COPY backend/migrations backend/migrations
COPY docs/config config
ENV PATH=/srv/.venv/bin:$PATH \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    CONFIG_DIR=/srv/config
USER 10001
EXPOSE 8000
# Client IPs come from X-Forwarded-For of the proxies in FORWARDED_ALLOW_IPS only (ASM-391).
CMD ["uvicorn", "app.main:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000", \
     "--proxy-headers", "--no-server-header"]
