"""Where the toolchains of ``hangmu-dev`` live (P-L ADR-001, ADR-013).

pnpm runs the Node workspace since the Flutter app and its Dart client were archived (ADR-013 item
7); its version is pinned by ``packageManager`` in the root ``package.json``. The e2e harness also
needs the PostgreSQL binaries the integration tests use.
"""

from __future__ import annotations

import os
import shutil
from pathlib import Path


class ToolMissingError(RuntimeError):
    pass


def pnpm() -> Path:
    """pnpm for the Node workspace (ADR-007); its version is pinned by ``packageManager``."""
    if found := shutil.which("pnpm"):
        return Path(found)
    raise ToolMissingError("pnpm not found on PATH (Node LTS and pnpm, ADR-001)")


def postgres() -> Path:
    """The folder of initdb, pg_ctl and psql: PG_BIN, PATH, then ~/.local/opt/pg*/pgsql/bin."""
    exe = "pg_ctl.exe" if os.name == "nt" else "pg_ctl"
    candidates = [Path(os.environ["PG_BIN"])] if os.environ.get("PG_BIN") else []
    if found := shutil.which("pg_ctl"):
        candidates.append(Path(found).parent)
    candidates += sorted(Path.home().glob(".local/opt/pg*/pgsql/bin"), reverse=True)
    if folder := next((c for c in candidates if (c / exe).exists()), None):
        return folder
    raise ToolMissingError("PostgreSQL binaries not found: set PG_BIN (initdb, pg_ctl, psql)")
