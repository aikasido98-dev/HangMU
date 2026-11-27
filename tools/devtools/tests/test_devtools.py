"""hangmu-dev: which toolchain it takes and how it tells a stale client (P-L ADR-001, ADR-008)."""

from pathlib import Path

import pytest

from hangmu_devtools import toolchain
from hangmu_devtools.__main__ import _differences


def test_a_stale_client_shows_changed_added_and_removed_files(tmp_path: Path) -> None:
    fresh, committed = tmp_path / "fresh", tmp_path / "committed"
    for root in (fresh, committed):
        (root / "lib").mkdir(parents=True)
        (root / "lib" / "same.dart").write_text("same", encoding="utf-8")
    (fresh / "lib" / "changed.dart").write_text("1", encoding="utf-8")
    (committed / "lib" / "changed.dart").write_text("2", encoding="utf-8")
    (fresh / "lib" / "new.dart").write_text("new", encoding="utf-8")
    (committed / "lib" / "model.g.dart").write_text("build_runner output", encoding="utf-8")
    assert sorted(_differences(fresh, committed)) == ["lib/changed.dart", "lib/new.dart"]


def test_only_the_pinned_generator_is_used(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(toolchain, "OPT", tmp_path)
    other = tmp_path / "openapi-generator-cli-7.0.0.jar"
    other.write_bytes(b"")
    monkeypatch.setenv("OPENAPI_GENERATOR_JAR", str(other))
    with pytest.raises(toolchain.ToolMissingError):
        toolchain.openapi_generator()
    pinned = tmp_path / f"openapi-generator-cli-{toolchain.OPENAPI_GENERATOR_VERSION}.jar"
    pinned.write_bytes(b"")
    monkeypatch.setenv("OPENAPI_GENERATOR_JAR", str(pinned))
    assert toolchain.openapi_generator() == pinned


def test_a_missing_pnpm_is_reported(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(toolchain.shutil, "which", lambda _name: None)
    with pytest.raises(toolchain.ToolMissingError, match="pnpm"):
        toolchain.pnpm()
