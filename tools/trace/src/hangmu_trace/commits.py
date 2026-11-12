"""Commit message rules (spec 31 §31.1, P-L §L.3, P-A1 §A.1).

Conventional Commits; ``feat`` and ``fix`` need a ``Refs: HM-…`` footer (AC/TC IDs may follow).
"""

from __future__ import annotations

import re
import subprocess

TYPES = (
    "feat",
    "fix",
    "docs",
    "style",
    "refactor",
    "perf",
    "test",
    "build",
    "ci",
    "chore",
    "revert",
)
_HEADER = re.compile(rf"^({'|'.join(TYPES)})(\([a-z0-9-]+\))?!?: \S.*$")
_REFS = re.compile(r"^Refs: HM-[A-Z]+-\d{3}(, (?:HM|AC|TC)-[A-Z]+-\d{2,3})*$", re.MULTILINE)
MAX_HEADER = 100


def problems(message: str) -> list[str]:
    lines = message.strip().splitlines()
    header = lines[0] if lines else ""
    if header.startswith(("Merge ", 'Revert "')):
        return []
    found: list[str] = []
    match = _HEADER.match(header)
    if match is None:
        found.append(f"header is not a Conventional Commit: {header!r}")
    elif match.group(1) in ("feat", "fix") and not _REFS.search(message):
        found.append(f"{match.group(1)} commits need a footer 'Refs: HM-…': {header!r}")
    if len(header) > MAX_HEADER:
        found.append(f"header longer than {MAX_HEADER} characters: {header!r}")
    return found


def messages_in_range(revision_range: str) -> list[str]:
    output = subprocess.run(
        ["git", "log", "--format=%B%x00", revision_range],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    ).stdout
    return [m for m in output.split("\x00") if m.strip()]
