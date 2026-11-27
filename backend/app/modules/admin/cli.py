"""``hangmu-admin bootstrap`` (spec 19 S13; DEC-067 item 6).

Run once, inside the cluster, by the Tech Lead, when no staff exist yet: it invites the two first
``super_admin`` and creates the sealed break-glass account. The links and codes show once, here and
nowhere else; read each code to its person directly (S9)::

    hangmu-admin bootstrap --admin an@hangmu.vn:"An Nguyễn" --admin binh@hangmu.vn:"Bình Lê" \\
        --break-glass vault@hangmu.vn:"Break-glass"
"""

from __future__ import annotations

import argparse
import asyncio
import sys

from app.core.settings import get_settings
from app.main import create_app

from .invites import Invited, Invites


def _person(value: str) -> tuple[str, str]:
    email, _, name = value.partition(":")
    if "@" not in email or not name.strip():
        raise argparse.ArgumentTypeError("expected EMAIL:NAME")
    return email, name.strip()


async def _bootstrap(admins: list[tuple[str, str]], glass: tuple[str, str]) -> list[Invited]:
    app = create_app(get_settings())
    await app.state.config.start()
    invites: Invites = app.state.invites
    try:
        return await invites.bootstrap(admins, glass)
    finally:
        await app.state.database.dispose()


def main() -> None:
    parser = argparse.ArgumentParser(prog="hangmu-admin")
    commands = parser.add_subparsers(dest="command", required=True)
    boot = commands.add_parser("bootstrap", help="invite the first two super_admin (19 S13)")
    boot.add_argument("--admin", type=_person, action="append", required=True)
    boot.add_argument("--break-glass", type=_person, required=True)
    args = parser.parse_args()
    loop = asyncio.SelectorEventLoop if sys.platform == "win32" else None
    try:
        made = asyncio.run(_bootstrap(args.admin, args.break_glass), loop_factory=loop)
    except (RuntimeError, ValueError) as refused:
        print(refused, file=sys.stderr)
        sys.exit(1)
    origin = get_settings().admin_origin or "http://localhost:3000"
    for invited in made:
        print(f"{invited.email}  {origin}/activate/{invited.token}  code {invited.code}")
