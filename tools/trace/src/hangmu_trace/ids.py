"""ID conventions of spec 00 §0.8 and P-A1 §A.1."""

from __future__ import annotations

import re
from collections.abc import Iterator

# Module codes listed in spec 00 §0.8. The register reports codes that are used but not listed.
MODULE_CODES: frozenset[str] = frozenset(
    {
        "GOV", "NAV", "UX", "AUTH", "PROF", "COMM", "MODR", "CHAT", "ROOM", "SRCH", "MATCH",
        "PRED", "QUIZ", "AI", "RDM", "BADGE", "ECON", "CLUB", "NOTI", "ADM", "DATA", "API", "RT",
        "NFR", "SEC", "PRIV", "LEGAL", "ANL", "QA", "OPS", "PROC",
    }
)  # fmt: skip

KINDS = ("HM", "AC", "TC")

ANY_ID = re.compile(
    r"\b(?:HM-[A-Z]+-\d{3}|AC-[A-Z]+-\d{2,3}|TC-[A-Z]+-\d{3}|DEC-\d{3}|ASM-\d{3}|CR-\d{3}"
    r"|APR-\d{3})\b|(?<![A-Za-z0-9-])X-\d{2}\b"
)
_FIRST = {
    "HM": re.compile(r"^(HM-([A-Z]+)-\d{3})\b(?!-)"),
    "AC": re.compile(r"^(AC-([A-Z]+)-\d{2,3})\b(?!-)"),
    "TC": re.compile(r"^(TC-([A-Z]+)-\d{3})\b(?!-)"),
}
_SCREEN = re.compile(r"^(([A-Z]{2,5})-\d{2})\b(?![-\d])")
_RANGE = re.compile(
    r"\b((?:HM|AC|TC)-[A-Z]+-)(\d{2,3})\s*(?:…|\.\.\.)\s*(?:(?:HM|AC|TC)-[A-Z]+-)?(\d{2,3})\b"
)


def kind_of(cell: str, screen_modules: frozenset[str]) -> tuple[str, str, str] | None:
    """Classify the first cell of a table row as (kind, id, module) when it defines an ID."""
    for kind, pattern in _FIRST.items():
        match = pattern.match(cell)
        if match:
            return kind, match.group(1), match.group(2)
    match = _SCREEN.match(cell)
    if match and match.group(2) in screen_modules:
        return "SCREEN", match.group(1), match.group(2)
    return None


def find_ids(text: str) -> Iterator[str]:
    """Every ID mentioned in ``text``, ranges such as ``AC-ROOM-01…04`` expanded."""
    yield from ANY_ID.findall(text)
    for prefix, start, end in _RANGE.findall(text):
        width = len(start)
        lo, hi = int(start), int(end)
        if 0 < hi - lo <= 200:
            for n in range(lo, hi + 1):
                yield f"{prefix}{n:0{width}d}"


def kind_prefix(id_: str) -> str:
    return id_.split("-", 1)[0]


def module_of(id_: str) -> str:
    parts = id_.split("-")
    return parts[1] if len(parts) == 3 else parts[0]


def sort_key(id_: str) -> tuple[str, str, int]:
    parts = id_.split("-")
    number = int(parts[-1]) if parts[-1].isdigit() else 0
    module = parts[1] if len(parts) == 3 else ""
    return (parts[0], module, number)
