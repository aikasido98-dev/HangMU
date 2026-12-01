"""hangmu-dev: how it tells a stale client, and which toolchain it needs (ADR-007, ADR-013)."""

from pathlib import Path

import pytest

from hangmu_devtools import toolchain
from hangmu_devtools.__main__ import _differences


def test_a_stale_client_shows_changed_added_and_removed_files(tmp_path: Path) -> None:
    fresh, committed = tmp_path / "fresh", tmp_path / "committed"
    for root in (fresh, committed):
        (root / "model").mkdir(parents=True)
        (root / "model" / "same.ts").write_text("same", encoding="utf-8")
    (fresh / "model" / "changed.ts").write_text("1", encoding="utf-8")
    (committed / "model" / "changed.ts").write_text("2", encoding="utf-8")
    (fresh / "model" / "new.ts").write_text("new", encoding="utf-8")
    (committed / "model" / "gone.ts").write_text("old", encoding="utf-8")
    assert sorted(_differences(fresh, committed)) == [
        "model/changed.ts",
        "model/gone.ts",
        "model/new.ts",
    ]


def test_a_missing_pnpm_is_reported(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(toolchain.shutil, "which", lambda _name: None)
    with pytest.raises(toolchain.ToolMissingError, match="pnpm"):
        toolchain.pnpm()
