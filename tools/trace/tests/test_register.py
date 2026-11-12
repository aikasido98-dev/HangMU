from pathlib import Path

from hangmu_trace.__main__ import cmd_register, generate
from hangmu_trace.build import build_links, build_register
from hangmu_trace.register import REGISTER_PATH, collect


def test_register_entries_and_links(spec_root: Path) -> None:
    model = collect(spec_root)
    register = build_register(model, build_links(model))
    reqs = {r["id"]: r for r in register["requirements"]}
    hm1 = reqs["HM-AUTH-001"]
    assert hm1["acceptance"] == ["AC-AUTH-01"]  # inferred through TC-AUTH-001
    assert hm1["tests"] == ["TC-AUTH-001"]
    assert hm1["decisions"] == ["DEC-001"]
    assert (hm1["status"], hm1["rev"]) == ("Draft", 1)
    assert hm1["also_defined_at"] == [
        {"source": "docs/spec/v3/phu_luc/P-F_F_API.md:11", "overridden": False}
    ]
    assert reqs["HM-API-201"]["chapter"] == "P-F"
    tcs = {t["id"]: t for t in register["test_cases"]}
    assert tcs["TC-AUTH-002"]["covers"] == []
    assert register["meta"]["counts"]["decisions"] == 3


def test_status_overlay_is_applied(spec_root: Path) -> None:
    overlay = spec_root / "docs/requirements/status.yaml"
    overlay.parent.mkdir(parents=True, exist_ok=True)
    overlay.write_text(
        "default_by_phase: {mvp: {status: Approved}}\n"
        "requirements: {HM-AUTH-001: {status: In progress, rev: 2}}\n",
        encoding="utf-8",
    )
    model = collect(spec_root)
    reqs = {r["id"]: r for r in build_register(model, build_links(model))["requirements"]}
    assert (reqs["HM-AUTH-001"]["status"], reqs["HM-AUTH-001"]["rev"]) == ("In progress", 2)
    assert reqs["HM-API-202"]["status"] == "Approved"  # MVP default
    assert reqs["HM-AUTH-002"]["status"] == "Draft"  # [V1] keeps the default


def test_check_mode_detects_stale_files(spec_root: Path) -> None:
    assert cmd_register(spec_root, check=True) == 1
    assert cmd_register(spec_root, check=False) == 0
    assert cmd_register(spec_root, check=True) == 0
    (spec_root / REGISTER_PATH).write_text("tampered\n", encoding="utf-8")
    assert cmd_register(spec_root, check=True) == 1


def test_generation_is_deterministic(spec_root: Path) -> None:
    assert generate(spec_root) == generate(spec_root)
