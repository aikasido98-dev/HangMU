"""Where the pinned toolchains live (P-L ADR-001).

Each tool is found from its environment variable, then ``PATH``, then the portable copy under
``~/.local/opt`` that a Windows development machine uses. Versions are pinned here and in ADR-001;
a different version found on the machine is refused, so generated code and lints stay the same.
"""

from __future__ import annotations

import os
import shutil
from pathlib import Path

FLUTTER_VERSION = "3.47.9"
OPENAPI_GENERATOR_VERSION = "7.27.0"
JAVA_MAJOR = "21"
OPT = Path.home() / ".local" / "opt"


class ToolMissingError(RuntimeError):
    pass


def _exe(name: str) -> str:
    return f"{name}.bat" if os.name == "nt" and name == "flutter" else name


def flutter() -> Path:
    candidates = []
    if root := os.environ.get("FLUTTER_ROOT"):
        candidates.append(Path(root) / "bin" / _exe("flutter"))
    if found := shutil.which("flutter"):
        candidates.append(Path(found))
    candidates.append(OPT / f"flutter-{FLUTTER_VERSION}" / "flutter" / "bin" / _exe("flutter"))
    for candidate in candidates:
        if candidate.exists():
            return candidate
    raise ToolMissingError(f"Flutter {FLUTTER_VERSION} not found (FLUTTER_ROOT, PATH, {OPT})")


def java() -> Path:
    candidates = []
    if home := os.environ.get("JAVA_HOME"):
        candidates.append(Path(home) / "bin" / "java")
    if found := shutil.which("java"):
        candidates.append(Path(found))
    portable = sorted(OPT.glob(f"jdk-{JAVA_MAJOR}*"), reverse=True)
    candidates += [jdk / "bin" / "java" for jdk in portable]
    for candidate in candidates:
        if candidate.exists() or candidate.with_suffix(".exe").exists():
            return candidate
    raise ToolMissingError(f"Java {JAVA_MAJOR} not found (JAVA_HOME, PATH, {OPT})")


def openapi_generator() -> Path:
    name = f"openapi-generator-cli-{OPENAPI_GENERATOR_VERSION}.jar"
    candidates = [Path(p) for p in [os.environ.get("OPENAPI_GENERATOR_JAR")] if p]
    candidates.append(OPT / "openapi-generator" / name)
    for candidate in candidates:
        if candidate.exists() and candidate.name == name:
            return candidate
    raise ToolMissingError(f"{name} not found (OPENAPI_GENERATOR_JAR, {OPT / 'openapi-generator'})")


def pnpm() -> Path:
    """pnpm for the Node workspace (ADR-007); its version is pinned by ``packageManager``."""
    if found := shutil.which("pnpm"):
        return Path(found)
    raise ToolMissingError("pnpm not found on PATH (Node LTS and pnpm, ADR-001)")
