"""``hangmu-dev gen [--check]``, ``hangmu-dev mobile-check`` and ``hangmu-dev web-check`` (just gen,
just check-client, just check-mobile, just check-web).

gen: the Dart client in ``packages/api_client_dart`` is regenerated from the OpenAPI contract with
OpenAPI Generator ``dart-dio`` (P-L ADR-008), and the TypeScript client in
``packages/api-client-ts/src`` with Orval (ADR-007); nobody edits them by hand. ``--check``
regenerates into a temporary folder and fails when a committed client differs, so contract and
clients move in the same PR. mobile-check: code generation, ``flutter analyze`` and
``flutter test`` of ``mobile``. web-check: install from the lockfile, then lint, typecheck and test
the Node workspace.
"""

from __future__ import annotations

import argparse
import filecmp
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from .toolchain import ToolMissingError, flutter, java, openapi_generator, pnpm

ROOT = Path(__file__).resolve().parents[4]
CONTRACT = ROOT / "contracts" / "openapi" / "hangmu.v1.yaml"
DART_CLIENT = ROOT / "packages" / "api_client_dart"
TS_CLIENT = ROOT / "packages" / "api-client-ts"
MOBILE = ROOT / "mobile"
DART_OPTIONS = ",".join(
    [
        "pubName=hangmu_api",
        "pubVersion=0.1.0",
        "pubDescription=Hang MU API client generated from contracts/openapi (do not edit)",
        "serializationLibrary=json_serializable",
        "equalityCheckMethod=equatable",
    ]
)


def _run(*cmd: str | Path, cwd: Path = ROOT, env: dict[str, str] | None = None) -> None:
    print("$", " ".join(str(c) for c in cmd), flush=True)
    environment = {**os.environ, **env} if env else None
    subprocess.run([str(c) for c in cmd], cwd=cwd, check=True, env=environment)


def _lf(out: Path) -> None:
    for generated in (f for f in out.rglob("*") if f.is_file()):  # LF everywhere, as git keeps it
        content = generated.read_bytes()
        if b"\r\n" in content:
            generated.write_bytes(content.replace(b"\r\n", b"\n"))


def _generate_ts(out: Path) -> None:
    """Orval writes into ``HM_CLIENT_OUT`` (see packages/api-client-ts/orval.config.ts)."""
    tool = pnpm()
    _run(tool, "install", "--frozen-lockfile")
    orval = (tool, "exec", "orval", "--config", "orval.config.ts")
    _run(*orval, cwd=TS_CLIENT, env={"HM_CLIENT_OUT": str(out)})
    _lf(out)


def _generate(out: Path) -> None:
    _run(
        java(),
        "-jar",
        openapi_generator(),
        "generate",
        "--input-spec",
        CONTRACT,
        "--generator-name",
        "dart-dio",
        "--output",
        out,
        "--additional-properties",
        DART_OPTIONS,
        "--global-property",
        "apiTests=false,modelTests=false,apiDocs=false,modelDocs=false",
        "--skip-validate-spec",
    )
    # The generator still writes sdk >=3.5; json_serializable emits null-aware map elements
    # (Dart 3.8), which the formatter refuses to parse under an older language version.
    pubspec = out / "pubspec.yaml"
    text = pubspec.read_text(encoding="utf-8")
    pubspec.write_text(text.replace("sdk: '>=3.5.0 <4.0.0'", "sdk: ^3.8.0"), encoding="utf-8")
    _lf(out)


def _differences(left: Path, right: Path) -> list[str]:
    ignore = [".dart_tool", "pubspec.lock", "build"]
    compared = filecmp.dircmp(left, right, ignore=ignore, shallow=False)  # by content, not mtime
    found: list[str] = []

    def walk(node: filecmp.dircmp[str], prefix: str) -> None:
        found.extend(prefix + name for name in node.left_only + node.right_only + node.diff_files)
        for name, child in node.subdirs.items():
            walk(child, f"{prefix}{name}/")

    walk(compared, "")
    return [name for name in found if not name.endswith(".g.dart")]  # build_runner output


def gen(check: bool) -> int:
    if not check:
        if DART_CLIENT.exists():
            shutil.rmtree(DART_CLIENT)
        _generate(DART_CLIENT)
        _generate_ts(TS_CLIENT / "src")
        return 0
    with tempfile.TemporaryDirectory() as tmp:
        fresh = Path(tmp) / "api_client_dart"
        _generate(fresh)
        stale = [f"api_client_dart/{name}" for name in _differences(fresh, DART_CLIENT)]
        fresh_ts = Path(tmp) / "api-client-ts"
        _generate_ts(fresh_ts)
        stale += [f"api-client-ts/src/{name}" for name in _differences(fresh_ts, TS_CLIENT / "src")]
    if stale:
        print("packages/ is out of date; run `just gen`:", *stale, sep="\n  ")
        return 1
    return 0


def mobile_check() -> int:
    sdk = flutter()
    dart = sdk.with_name("dart.bat" if sdk.suffix == ".bat" else "dart")
    for package in (DART_CLIENT, MOBILE):
        _run(sdk, "pub", "get", cwd=package)
        _run(dart, "run", "build_runner", "build", cwd=package)
    _run(sdk, "analyze", "--fatal-infos", cwd=MOBILE)
    _run(sdk, "test", cwd=MOBILE)
    return 0


def web_check() -> int:
    tool = pnpm()
    _run(tool, "install", "--frozen-lockfile")
    for step in ("lint", "typecheck", "test"):
        _run(tool, "-r", "--if-present", step)
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(prog="hangmu-dev")
    commands = parser.add_subparsers(dest="command", required=True)
    gen_parser = commands.add_parser("gen", help="regenerate the API clients from the contract")
    gen_parser.add_argument("--check", action="store_true", help="fail when they are stale")
    commands.add_parser("mobile-check", help="codegen, analyze and test the Flutter app")
    commands.add_parser("web-check", help="install, lint, typecheck and test the Node workspace")
    args = parser.parse_args()
    checks = {"mobile-check": mobile_check, "web-check": web_check}
    try:
        code = gen(args.check) if args.command == "gen" else checks[args.command]()
    except ToolMissingError as missing:
        print(missing, file=sys.stderr)
        code = 2
    except subprocess.CalledProcessError as failed:
        code = failed.returncode or 1
    sys.exit(code)
