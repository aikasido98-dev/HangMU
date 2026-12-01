"""Where the toolchains of ``hangmu-dev`` live (P-L ADR-001, ADR-013).

Only pnpm is needed since the Flutter app and its Dart client were archived (ADR-013 item 7); its
version is pinned by ``packageManager`` in the root ``package.json``.
"""

from __future__ import annotations

import shutil
from pathlib import Path


class ToolMissingError(RuntimeError):
    pass


def pnpm() -> Path:
    """pnpm for the Node workspace (ADR-007); its version is pinned by ``packageManager``."""
    if found := shutil.which("pnpm"):
        return Path(found)
    raise ToolMissingError("pnpm not found on PATH (Node LTS and pnpm, ADR-001)")
