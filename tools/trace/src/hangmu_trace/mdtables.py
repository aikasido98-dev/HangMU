"""Minimal GitHub-flavoured Markdown reader: headings and pipe tables with source positions."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

_SEPARATOR = re.compile(r"^\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)*\|?$")
_HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*#*$")


@dataclass(frozen=True, slots=True)
class Heading:
    line: int
    level: int
    text: str


@dataclass(frozen=True, slots=True)
class Row:
    file: str
    line: int
    section: str
    header: tuple[str, ...]
    cells: tuple[str, ...]

    def column(self, *keywords: str) -> str | None:
        """First cell whose header contains one of ``keywords`` (case-insensitive)."""
        for idx, name in enumerate(self.header):
            low = name.lower()
            if idx < len(self.cells) and any(k in low for k in keywords):
                return self.cells[idx]
        return None

    @property
    def text(self) -> str:
        return " | ".join(self.cells)


def clean_cell(cell: str) -> str:
    return cell.strip()


def split_cells(line: str) -> list[str]:
    """Split a table row on unescaped pipes, as GFM does (pipes inside code spans split too)."""
    body = line.strip()
    if body.startswith("|"):
        body = body[1:]
    if body.endswith("|") and not body.endswith("\\|"):
        body = body[:-1]
    cells: list[str] = []
    buf: list[str] = []
    i = 0
    while i < len(body):
        ch = body[i]
        if ch == "\\" and i + 1 < len(body) and body[i + 1] == "|":
            buf.append("|")
            i += 2
            continue
        if ch == "|":
            cells.append("".join(buf))
            buf = []
        else:
            buf.append(ch)
        i += 1
    cells.append("".join(buf))
    return [clean_cell(c) for c in cells]


def strip_markup(cell: str) -> str:
    """Remove emphasis and code markers around an identifier cell."""
    return cell.strip().strip("*_`").strip()


def parse_markdown(path: Path, rel: str) -> tuple[list[Heading], list[Row], list[str]]:
    """Return headings, table body rows (with the nearest heading) and raw lines of ``path``."""
    lines = path.read_text(encoding="utf-8").splitlines()
    headings: list[Heading] = []
    rows: list[Row] = []
    section = ""
    in_fence = False
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if stripped.startswith("```"):
            in_fence = not in_fence
            i += 1
            continue
        if in_fence:
            i += 1
            continue
        match = _HEADING.match(stripped)
        if match:
            heading = Heading(i + 1, len(match.group(1)), match.group(2).strip())
            headings.append(heading)
            section = heading.text
            i += 1
            continue
        if (
            stripped.startswith("|")
            and i + 1 < len(lines)
            and _SEPARATOR.match(lines[i + 1].strip())
        ):
            header = tuple(strip_markup(c) for c in split_cells(stripped))
            j = i + 2
            while j < len(lines) and lines[j].strip().startswith("|"):
                rows.append(Row(rel, j + 1, section, header, tuple(split_cells(lines[j]))))
                j += 1
            i = j
            continue
        i += 1
    return headings, rows, lines
