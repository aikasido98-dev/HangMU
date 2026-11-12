"""Command line: ``hangmu-trace register [--check]``."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .build import build_links, build_register, render_register
from .commits import messages_in_range, problems
from .coverage import render_coverage
from .decisions import render_decision_log
from .register import (
    CHAPTER_02,
    COVERAGE_PATH,
    DECISION_LOG_PATH,
    REGISTER_PATH,
    SPEC_DIR,
    collect,
)


def find_root(start: Path) -> Path:
    for candidate in (start, *start.parents):
        if (candidate / SPEC_DIR).is_dir():
            return candidate
    raise SystemExit(f"cannot find {SPEC_DIR} above {start}")


def generate(root: Path) -> dict[Path, str]:
    model = collect(root)
    links = build_links(model)
    register = build_register(model, links)
    return {
        REGISTER_PATH: render_register(register),
        COVERAGE_PATH: render_coverage(model, links, register),
        DECISION_LOG_PATH: render_decision_log(
            model.decisions,
            model.confirmations,
            f"{SPEC_DIR.as_posix()}/{CHAPTER_02}",
            model.digest,
        ),
    }


def cmd_register(root: Path, check: bool) -> int:
    outputs = generate(root)
    stale = [
        path
        for path, content in outputs.items()
        if not (root / path).exists() or (root / path).read_text(encoding="utf-8") != content
    ]
    if check:
        for path in stale:
            print(f"STALE {path.as_posix()} — run `just register` and commit the result")
        return 1 if stale else 0
    for path, content in outputs.items():
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8", newline="\n")
        print(f"wrote {path.as_posix()}")
    return 0


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(prog="hangmu-trace")
    sub = parser.add_subparsers(dest="command", required=True)
    reg = sub.add_parser("register", help="generate register.yaml, coverage.md and decision-log.md")
    reg.add_argument("--check", action="store_true", help="exit 1 when generated files are stale")
    reg.add_argument("--root", type=Path, default=None)
    com = sub.add_parser("commits", help="check commit messages (spec 31 §31.1)")
    source = com.add_mutually_exclusive_group(required=True)
    source.add_argument("--range", help="git revision range, e.g. origin/main..HEAD")
    source.add_argument("--message-file", type=Path, help="commit-msg hook file")
    args = parser.parse_args(argv)
    if args.command == "commits":
        return cmd_commits(args.range, args.message_file)
    root = find_root(args.root or Path.cwd())
    if args.command == "register":
        return cmd_register(root, args.check)
    return 2


def cmd_commits(revision_range: str | None, message_file: Path | None) -> int:
    if message_file is not None:
        messages = [message_file.read_text(encoding="utf-8")]
    else:
        messages = messages_in_range(str(revision_range))
    found = [problem for message in messages for problem in problems(message)]
    for problem in found:
        print(f"COMMIT {problem}")
    return 1 if found else 0


if __name__ == "__main__":
    raise SystemExit(main())
