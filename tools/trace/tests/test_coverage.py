from pathlib import Path

from hangmu_trace.__main__ import generate
from hangmu_trace.register import COVERAGE_PATH


def test_coverage_reports_every_gap_kind(spec_root: Path) -> None:
    coverage = generate(spec_root)[COVERAGE_PATH]
    assert "HM-AUTH-404" in coverage  # referenced, never defined
    assert "TC-AUTH-002" in coverage  # test case without AC/HM
    assert "X-09" in coverage  # referenced, missing from spec 02 §2.6
    assert "02 (2. Quyết định)" in coverage  # chapter without any HM
    assert "HM-AUTH-001: chương" in coverage  # chapter + appendix, appendix not overridden
