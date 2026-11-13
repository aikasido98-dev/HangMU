"""Contract checks of every PR (spec 03 §3.9 PR stage; §3.14 TC-API-001, TC-API-002).

contracts/openapi/hangmu.v1.yaml is the source of truth (spec 03 §3.2): the backend serves exactly
the declared operations and error codes, and every operation traces to the Register.
"""

from collections.abc import Iterator
from pathlib import Path
from typing import Any

import yaml

from app.core.errors import CoreError, registered_codes
from app.core.ratelimit import EXTENSION, LimitClass
from app.core.settings import Settings
from app.main import create_app

ROOT = Path(__file__).resolve().parents[3]
SPEC: dict[str, Any] = yaml.safe_load(
    (ROOT / "contracts/openapi/hangmu.v1.yaml").read_text(encoding="utf-8")
)
STRINGS: dict[str, str] = yaml.safe_load(
    (ROOT / "contracts/strings/errors.vi.yaml").read_text(encoding="utf-8")
)
NFR_CLASSES = {"c1", "c2", "c3", "c4", "ai_pre", "ai_full"}  # spec 03 §3.12
METHODS = {"get", "put", "post", "patch", "delete"}
BASE = SPEC["servers"][0]["url"]
ERROR_CODES: list[str] = SPEC["components"]["schemas"]["ErrorCode"]["enum"]


def operations() -> Iterator[tuple[str, str, dict[str, Any]]]:
    for path, item in SPEC["paths"].items():
        for method, operation in item.items():
            if method in METHODS:
                yield path, method, operation


def test_tc_api_001_every_operation_traces_to_the_register_and_has_an_nfr_class() -> None:
    register = yaml.safe_load(
        (ROOT / "docs/requirements/register.yaml").read_text(encoding="utf-8")
    )
    known = {r["id"] for r in register["requirements"]}
    for path, method, operation in operations():
        requirements = set(operation.get("x-requirements") or [])
        assert requirements, f"{method.upper()} {path}: x-requirements is empty"
        assert requirements <= known, f"{method.upper()} {path}: {requirements - known} unknown"
        assert operation.get("x-nfr-class") in NFR_CLASSES, f"{method.upper()} {path}"


def test_tc_api_002_every_error_code_has_one_vietnamese_text() -> None:
    assert len(ERROR_CODES) == len(set(ERROR_CODES))
    assert set(ERROR_CODES) == set(STRINGS)
    assert all(isinstance(STRINGS[code], str) and STRINGS[code].strip() for code in ERROR_CODES)


def test_backend_error_codes_match_the_contract() -> None:
    # Importing app.main imports every module, and each module registers its own codes.
    assert {code.value for code in CoreError} <= set(registered_codes())
    assert set(registered_codes()) == set(ERROR_CODES)


def served_operations() -> dict[tuple[str, str], dict[str, Any]]:
    # FastAPI's own route walk also covers included routers (no longer flattened in app.routes).
    generated = create_app(Settings(app_env="ci")).openapi()
    return {
        (method, path.removeprefix(BASE)): operation
        for path, item in generated["paths"].items()
        if path.startswith(BASE + "/")
        for method, operation in item.items()
        if method in METHODS
    }


def test_backend_serves_exactly_the_declared_operations() -> None:
    assert set(served_operations()) == {(method, path) for path, method, _ in operations()}


def test_every_operation_has_a_rate_limit_class_enforced_by_its_route() -> None:
    assert SPEC["components"]["schemas"]["LimitClass"]["enum"] == [c.value for c in LimitClass]
    served = served_operations()
    for path, method, operation in operations():
        declared = operation.get(EXTENSION)
        assert declared in set(LimitClass), f"{method.upper()} {path}: no {EXTENSION}"
        assert served[method, path].get(EXTENSION) == declared, f"{method.upper()} {path}"
        rate_limited = {"$ref": "#/components/responses/RateLimited"}
        assert operation["responses"].get("429") == rate_limited, f"{method.upper()} {path}"


def test_error_responses_use_the_shared_envelope() -> None:
    shared = {"$ref": "#/components/responses/Error"}
    for path, method, operation in operations():
        for status, response in operation["responses"].items():
            if str(status) == "429":
                continue  # RateLimited: the same envelope plus Retry-After and RateLimit-*
            if status == "default" or str(status)[0] in "45":
                assert response == shared, f"{method} {path}"
    rate_limited = SPEC["components"]["responses"]["RateLimited"]
    assert rate_limited["content"] == SPEC["components"]["responses"]["Error"]["content"]
    assert {"Retry-After", "RateLimit-Limit", "RateLimit-Remaining"} <= set(rate_limited["headers"])
