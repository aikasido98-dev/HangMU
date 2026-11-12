from pathlib import Path

import pytest

from app.core.config import Registry, RegistryError, parse_value
from app.core.settings import Settings

REPO_CONFIG = Settings(app_env="ci").config_dir


def test_repository_registry_loads_in_every_environment() -> None:
    for env in ("local", "ci", "staging", "production"):
        registry = Registry.load(REPO_CONFIG, env)
        assert registry.value("api.idempotency.ttl_hours") == 24
    prod = Registry.load(REPO_CONFIG, "production")
    assert prod.value("outbox.max_attempts") == 10  # raw "10 → `dead` và cảnh báo …"
    assert prod.value("migration.lock_timeout_seconds") == 5  # raw "5 giây"
    assert prod.value("qa.test_hooks.allowed_envs") == ["local", "ci", "staging"]
    assert prod.value("feature.pred.enabled") is False
    assert prod.value("ops.chat.send.enabled") is True  # registry columns swapped, see meta
    assert Registry.load(REPO_CONFIG, "local").value("feature.pred.enabled") is True


def test_flags_fail_safe_and_v1_flags_are_not_readable() -> None:
    registry = Registry.load(REPO_CONFIG, "staging")
    kinds = {e.key: (e.flag, e.fail_safe) for e in registry.flags()}
    assert kinds["feature.ai.enabled"] == ("gate", False)
    assert kinds["ops.noti.push.enabled"] == ("kill_switch", None)
    assert kinds["feature.srch.enabled"] == ("release", False)
    with pytest.raises(KeyError, match=r"registry\.meta\.yaml"):
        registry.value("feature.chat.typing.enabled")


@pytest.mark.parametrize(
    ("raw", "type_", "expected"),
    [
        ("780.000", "int", 780000),
        ("26.000", "int", 26000),
        ("42", "int", 42),
        ("0,90", "float", 0.9),
        ("true", "bool", True),
        ("50, 80, 100", "list[int]", [50, 80, 100]),
    ],
)
def test_parse_value(raw: str, type_: str, expected: object) -> None:
    assert parse_value(raw, type_) == expected


def test_parse_value_rejects_prose() -> None:
    with pytest.raises(RegistryError):
        parse_value("60 thì được chạy lại", "int")


def _write(tmp: Path, raw: str, meta: str) -> Path:
    (tmp / "registry.yaml").write_text(raw, encoding="utf-8")
    (tmp / "registry.meta.yaml").write_text(meta, encoding="utf-8")
    return tmp


@pytest.mark.parametrize(
    ("meta", "message"),
    [
        (
            "x.flag: {type: bool, flag: gate, parse: per_env, values: {production: true}}",
            "does not state production: true",
        ),
        ("x.missing: {type: int}", "not in registry.yaml"),
        ("x.old: {type: int}", "alias"),
        ("x.flag: {type: bool, parse: manual, values: {default: true}}", "needs `source`"),
        ("x.num: {type: int, flag: gate}", "flags are booleans"),
        ("x.num: {type: int, values: {production: 2}}", "need parse=per_env"),
    ],
)
def test_inconsistent_metadata_is_rejected(tmp_path: Path, meta: str, message: str) -> None:
    raw = (
        'x.flag: {value: "production: false; staging: true"}\nx.num: {value: "7"}\n'
        "aliases: {x.old: x.num}\n"
    )
    with pytest.raises(RegistryError, match=message):
        Registry.load(_write(tmp_path, raw, meta), "production")
