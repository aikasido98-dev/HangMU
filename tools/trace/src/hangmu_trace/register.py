"""Requirement Register generated from spec v3.1 (spec 31 §31.7 P-00; P-A1 §A.1, §A.4)."""

from __future__ import annotations

import hashlib
import re
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from . import ids
from .decisions import Decision, ExternalConfirmation, parse_chapter_02
from .mdtables import Heading, Row, parse_markdown, strip_markup

SPEC_DIR = Path("docs/spec/v3")
REGISTER_PATH = Path("docs/requirements/register.yaml")
COVERAGE_PATH = Path("docs/requirements/coverage.md")
STATUS_PATH = Path("docs/requirements/status.yaml")
DECISION_LOG_PATH = Path("docs/decisions/decision-log.md")
CHAPTER_02 = "chuong/02_Quyet_dinh_da_chot.md"

# P-A1 §A.1 lifecycle. "Superseded-by <ID>" is validated separately.
STATUSES = ("Draft", "Approved", "In progress", "Implemented", "Verified", "Released", "Deprecated")
_HM_IN_TEXT = re.compile(r"\bHM-([A-Z]+)-\d{3}\b")
_LABEL_TAGS = ("[XNBN]", "[V1]", "[V2]", "BẤT BIẾN", "ĐÃ CHỐT")


@dataclass
class Definition:
    id: str
    kind: str
    module: str
    file: str
    line: int
    section: str
    text: str
    sources: str
    label: str
    phase: str
    phase_note: str
    refs: set[str]
    overridden: bool = False

    @property
    def location(self) -> str:
        return f"{self.file}:{self.line}"

    @property
    def in_chapter(self) -> bool:
        return "/chuong/" in self.file


@dataclass
class Model:
    digest: str
    files: list[str]
    headings: dict[str, list[Heading]]
    defs: dict[str, list[Definition]]
    references: dict[str, list[str]]
    decisions: list[Decision]
    confirmations: list[ExternalConfirmation]
    status: dict[str, dict[str, Any]] = field(default_factory=dict)

    def primary(self, id_: str) -> Definition:
        candidates = self.defs[id_]
        chapter = [d for d in candidates if d.in_chapter]
        if chapter:
            return chapter[0]
        live = [d for d in candidates if not d.overridden]
        return (live or candidates)[0]

    def of_kind(self, kind: str) -> list[str]:
        return sorted((i for i, ds in self.defs.items() if ds[0].kind == kind), key=ids.sort_key)


def shorten(text: str, limit: int) -> str:
    text = " ".join(text.split())
    return text if len(text) <= limit else text[: limit - 1].rstrip() + "…"


def chapter_code(rel: str) -> str:
    name = rel.rsplit("/", 1)[-1]
    if "/chuong/" in rel:
        return name.split("_", 1)[0]
    return name.split("_", 1)[0]  # e.g. "P-F"


def spec_digest(root: Path) -> str:
    sha = hashlib.sha256()
    for path in sorted((root / SPEC_DIR).rglob("*")):
        if path.is_file():
            sha.update(path.relative_to(root).as_posix().encode())
            sha.update(b"\0")
            sha.update(path.read_bytes())
    return sha.hexdigest()


def _split_row(row: Row, kind: str) -> tuple[str, str, str]:
    """(main text, source/trace text, label text) of a definition row."""
    main: list[str] = []
    meta: list[str] = []
    label: list[str] = []
    for idx in range(1, len(row.cells)):
        cell = row.cells[idx]
        if not cell:
            continue
        name = row.header[idx] if idx < len(row.header) else ""
        low = name.lower()
        if "nhãn" in low or "phase" in low:
            label.append(cell)
        elif any(k in low for k in ("nguồn", "truy vết", "chương")):
            meta.append(cell)
        elif kind == "AC" and name:
            main.append(f"{name}: {cell}")
        else:
            main.append(cell)
    return " · ".join(main), " · ".join(meta), " ".join(label)


def _phase(text: str, label: str, section: str) -> tuple[str, str]:
    head = text.lstrip()[:8]
    for tag, phase in (("[V2]", "v2"), ("[V1]", "v1")):
        if tag in label or head.startswith(tag) or tag in section:
            return phase, ""
    mentioned = [t for t in ("[V1]", "[V2]") if t in text]
    return "mvp", ("nội dung có nhắc " + ", ".join(mentioned)) if mentioned else ""


def _labels(text: str, label: str) -> str:
    tags = [t for t in _LABEL_TAGS if t in label or t in text[:40]]
    return " ".join(dict.fromkeys(tags)) or label


def collect(root: Path) -> Model:
    spec = root / SPEC_DIR
    paths = sorted((spec / "chuong").glob("*.md")) + sorted((spec / "phu_luc").glob("*.md"))
    parsed: list[tuple[str, list[Heading], list[Row], list[str]]] = []
    modules_in_use: set[str] = set()
    for path in paths:
        rel = path.relative_to(root).as_posix()
        headings, rows, lines = parse_markdown(path, rel)
        parsed.append((rel, headings, rows, lines))
        for line in lines:
            modules_in_use.update(_HM_IN_TEXT.findall(line))
    screen_modules = frozenset(ids.MODULE_CODES | modules_in_use)

    defs: dict[str, list[Definition]] = defaultdict(list)
    references: dict[str, list[str]] = defaultdict(list)
    override_ids: dict[str, set[str]] = defaultdict(set)
    for rel, _headings, rows, lines in parsed:
        for number, line in enumerate(lines, start=1):
            for found in dict.fromkeys(ids.find_ids(line)):
                references[found].append(f"{rel}:{number}")
        for row in rows:
            if not row.cells:
                continue
            if "ghi đè" in row.section.lower():
                override_ids[rel].update(ids.find_ids(row.text))
                continue
            classified = ids.kind_of(strip_markup(row.cells[0]), screen_modules)
            if classified is None:
                continue
            kind, id_, module = classified
            main, meta, label = _split_row(row, kind)
            phase, note = _phase(main, label, row.section)
            refs = set(ids.find_ids(row.text)) - {id_}
            defs[id_].append(
                Definition(
                    id_,
                    kind,
                    module,
                    rel,
                    row.line,
                    row.section,
                    main,
                    meta,
                    _labels(main, label),
                    phase,
                    note,
                    refs,
                )
            )
    chapter_override_ids = set().union(
        *(found for rel, found in override_ids.items() if "/chuong/" in rel)
    )
    for definitions in defs.values():
        for d in definitions:
            if not d.in_chapter:
                d.overridden = d.id in override_ids[d.file] or d.id in chapter_override_ids

    decisions, confirmations = parse_chapter_02(
        spec / CHAPTER_02, (SPEC_DIR / CHAPTER_02).as_posix()
    )
    return Model(
        digest=spec_digest(root),
        files=[p[0] for p in parsed],
        headings={p[0]: p[1] for p in parsed},
        defs=dict(defs),
        references=dict(references),
        decisions=decisions,
        confirmations=confirmations,
        status=load_status(root),
    )


def load_status(root: Path) -> dict[str, dict[str, Any]]:
    """Status overlay: ``default_by_phase`` (e.g. G1 approves every MVP requirement) and
    per-ID ``requirements`` entries. Returned flat: ``phase:<name>`` keys hold the defaults."""
    path = root / STATUS_PATH
    if not path.exists():
        return {}
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    if not isinstance(data, dict) or set(data) - {"default_by_phase", "requirements"}:
        raise ValueError(f"{STATUS_PATH}: expected keys default_by_phase and requirements")
    flat = {f"phase:{k}": dict(v or {}) for k, v in (data.get("default_by_phase") or {}).items()}
    flat.update({str(k): dict(v or {}) for k, v in (data.get("requirements") or {}).items()})
    for id_, entry in flat.items():
        status = str(entry.get("status", "Draft"))
        if status not in STATUSES and not re.fullmatch(r"Superseded-by \S+", status):
            raise ValueError(f"{STATUS_PATH}: {id_} has invalid status {status!r}")
    return flat
