"""``hangmu-dev gen [--check]`` and ``hangmu-dev web-check`` (just gen, just check-client,
just check-web).

gen: the TypeScript client in ``packages/api-client-ts/src`` is regenerated from the OpenAPI
contract with Orval (ADR-007, ADR-013); nobody edits it by hand. ``--check`` regenerates into a
temporary folder and fails when the committed client differs, so contract and client move in the
same PR. The Dart client left with the Flutter app (ADR-013 item 7). web-check: install from the
lockfile, then lint, typecheck and test the Node workspace.
"""

from __future__ import annotations

import argparse
import filecmp
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from .toolchain import ToolMissingError, pnpm

ROOT = Path(__file__).resolve().parents[4]
TS_CLIENT = ROOT / "packages" / "api-client-ts"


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


def _differences(left: Path, right: Path) -> list[str]:
    compared = filecmp.dircmp(left, right, shallow=False)  # by content, not mtime
    found: list[str] = []

    def walk(node: filecmp.dircmp[str], prefix: str) -> None:
        found.extend(prefix + name for name in node.left_only + node.right_only + node.diff_files)
        for name, child in node.subdirs.items():
            walk(child, f"{prefix}{name}/")

    walk(compared, "")
    return found


def gen(check: bool) -> int:
    if not check:
        _generate_ts(TS_CLIENT / "src")
        return 0
    with tempfile.TemporaryDirectory() as tmp:
        fresh = Path(tmp) / "api-client-ts"
        _generate_ts(fresh)
        stale = [f"api-client-ts/src/{name}" for name in _differences(fresh, TS_CLIENT / "src")]
    if stale:
        print("packages/ is out of date; run `just gen`:", *stale, sep="\n  ")
        return 1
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
    gen_parser = commands.add_parser("gen", help="regenerate the API client from the contract")
    gen_parser.add_argument("--check", action="store_true", help="fail when it is stale")
    commands.add_parser("web-check", help="install, lint, typecheck and test the Node workspace")
    args = parser.parse_args()
    try:
        code = gen(args.check) if args.command == "gen" else web_check()
    except ToolMissingError as missing:
        print(missing, file=sys.stderr)
        code = 2
    except subprocess.CalledProcessError as failed:
        code = failed.returncode or 1
    sys.exit(code)


if __name__ == "__main__":
    main()
