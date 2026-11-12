from pathlib import Path

import pytest

from hangmu_trace.register import collect


def test_collect_prefers_chapters_and_flags_overrides(spec_root: Path) -> None:
    model = collect(spec_root)
    assert set(model.of_kind("HM")) == {"HM-AUTH-001", "HM-AUTH-002", "HM-API-201", "HM-API-202"}
    primary = model.primary("HM-AUTH-001")
    assert primary.location.endswith("10_AUTH_Tai_khoan.md:5")
    assert [d.overridden for d in model.defs["HM-AUTH-001"] if not d.in_chapter] == [False]
    assert model.defs["HM-API-201"][0].overridden is True
    assert model.primary("HM-AUTH-002").phase == "v1"
    assert model.of_kind("SCREEN") == ["AUTH-01"]
    assert "HM-AUTH-404" in model.references and "HM-AUTH-404" not in model.defs


def test_collect_reads_decisions_and_confirmations(spec_root: Path) -> None:
    model = collect(spec_root)
    assert [d.id for d in model.decisions] == ["DEC-001", "DEC-013", "DEC-032"]
    assert "[V1]" in model.decisions[2].tags
    assert [(c.id, dict(c.fields)["Gate"]) for c in model.confirmations] == [("X-01", "Beta")]


def test_invalid_status_overlay_is_rejected(spec_root: Path) -> None:
    overlay = spec_root / "docs/requirements/status.yaml"
    overlay.parent.mkdir(parents=True, exist_ok=True)
    overlay.write_text("requirements: {HM-AUTH-001: {status: Done}}\n", encoding="utf-8")
    with pytest.raises(ValueError, match="invalid status"):
        collect(spec_root)
