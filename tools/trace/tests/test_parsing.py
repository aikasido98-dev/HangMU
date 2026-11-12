from pathlib import Path

from hangmu_trace import ids
from hangmu_trace.mdtables import parse_markdown, split_cells

MODULES = frozenset(ids.MODULE_CODES | {"MINR"})


def test_split_cells_handles_escaped_pipes_and_borders() -> None:
    assert split_cells("| a | b \\| c | `x` |") == ["a", "b | c", "`x`"]


def test_parse_markdown_tracks_sections_and_skips_fences(tmp_path: Path) -> None:
    doc = tmp_path / "doc.md"
    doc.write_text(
        "# Title\n## 1.2. Yêu cầu\n| ID | Yêu cầu |\n| --- | --- |\n| HM-AUTH-001 | text |\n"
        "```\n| HM-AUTH-999 | in fence |\n| --- | --- |\n```\n",
        encoding="utf-8",
    )
    headings, rows, lines = parse_markdown(doc, "doc.md")
    assert [h.text for h in headings] == ["Title", "1.2. Yêu cầu"]
    assert [(r.line, r.cells[0], r.source) for r in rows] == [
        (3, "ID", "header"),
        (5, "HM-AUTH-001", "table"),
    ]
    assert len(lines) == 9


def test_kind_of_accepts_module_screens_only() -> None:
    assert ids.kind_of("HM-AUTH-001", MODULES) == ("HM", "HM-AUTH-001", "AUTH")
    assert ids.kind_of("AC-API-11", MODULES) == ("AC", "AC-API-11", "API")
    assert ids.kind_of("TC-RT-001 (mới)", MODULES) == ("TC", "TC-RT-001", "RT")
    assert ids.kind_of("MINR-01", MODULES) == ("SCREEN", "MINR-01", "MINR")
    assert ids.kind_of("TV-01", MODULES) is None
    assert ids.kind_of("SCN-01", MODULES) is None
    assert ids.kind_of("M.15 AC-ROOM-01", MODULES) is None


def test_find_ids_expands_ranges_and_ignores_partial_words() -> None:
    found = list(ids.find_ids("AC-ROOM-01…04, X-07, MAX-07, DEC-013"))
    assert {"AC-ROOM-01", "AC-ROOM-02", "AC-ROOM-03", "AC-ROOM-04", "X-07", "DEC-013"} <= set(found)
    assert "X-07" in found and not any(f.endswith("MAX-07") for f in found)
    assert ids.sort_key("HM-AUTH-010") > ids.sort_key("HM-AUTH-009")


def test_ids_defined_in_bullets_and_header_rows_are_rows(tmp_path: Path) -> None:
    doc = tmp_path / "doc.md"
    doc.write_text(
        "## F.4\n| HM-API-212 | Quy tắc Idempotency-Key |\n| --- | --- |\n| Bắt buộc | POST |\n"
        "- HM-API-213: post trả `version` và `ETag`\n- **AC-PRED-01.** Given deadline D\n"
        "- xem HM-API-214 ở trên\n",
        encoding="utf-8",
    )
    _, rows, _ = parse_markdown(doc, "doc.md")
    defined = [(r.cells[0], r.source) for r in rows if ids.kind_of(r.cells[0], MODULES)]
    assert defined == [("HM-API-212", "header"), ("HM-API-213", "bullet"), ("AC-PRED-01", "bullet")]
