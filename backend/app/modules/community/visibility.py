"""Who sees which post and comment: one predicate for every way of reading (spec 12 R16, R18, R42,
HM-COMM-112; 18 §18.3.3; 22 §22.7; DEC-065 item 5).

A post shows to a viewer when it is ``published``, its author is neither deleted, waiting for
deletion nor under the guardian lock, no block stands between them either way, and it is for all
audiences or the viewer is an adult or its author. Authors who are ``suspended`` or ``restricted``
keep their posts visible (R16). A comment shows when its post shows, it is ``published``, and the
same author, block and audience conditions hold for its own author. Authors see their own content
in every state but ``deleted`` where 12 says so (detail, own lists), never in the feed (R18).

The builders take the aliases of the content row and of its author's ``users`` row; the SQL uses
the parameters ``:viewer`` (uuid) and ``:viewer_adult`` (bool, read from ``users``, never a token).
Adult means 18 or older and not under age review: a member of unknown age, or one whose age is being
reviewed (and so reads as the younger band suspected, 18 §18.3.3), never sees ``adults_only``.
"""

from __future__ import annotations


def author_shown(a: str) -> str:
    return (
        f"{a}.status <> 'deleted' AND {a}.deletion_scheduled_for IS NULL"
        f" AND NOT {a}.guardian_pending_lock"
    )


def blocked(author: str) -> str:
    """A block between the viewer and ``author`` in either direction."""
    return (
        "EXISTS (SELECT 1 FROM user_blocks b WHERE b.removed_at IS NULL"  # noqa: S608
        f" AND ((b.blocker_id = :viewer AND b.blocked_id = {author})"
        f" OR (b.blocker_id = {author} AND b.blocked_id = :viewer)))"
    )


def _shown(row: str, a: str) -> str:
    return (
        f"{row}.status = 'published' AND {author_shown(a)} AND NOT {blocked(f'{row}.author_id')}"
        f" AND ({row}.audience_restriction = 'all' OR :viewer_adult OR {row}.author_id = :viewer)"
    )


def post_shown(p: str = "p", a: str = "a") -> str:
    return _shown(p, a)


def post_open(p: str = "p", a: str = "a") -> str:
    """The detail and the author's own list: the author also sees every state but deleted."""
    return f"(({_shown(p, a)}) OR ({p}.author_id = :viewer AND {p}.status <> 'deleted'))"


def comment_shown(c: str = "c", a: str = "a") -> str:
    return _shown(c, a)


def comment_open(c: str = "c", a: str = "a") -> str:
    """A comment waiting for a moderator shows to its author only (12 §12.4)."""
    return f"(({_shown(c, a)}) OR ({c}.author_id = :viewer AND {c}.status = 'pending_moderation'))"


def hidden_for_minor(c: str = "c", a: str = "a") -> str:
    """An adults-only comment a viewer under 18 sees as "Nội dung đã ẩn" (R42)."""
    return (
        f"{c}.status = 'published' AND {author_shown(a)} AND NOT {blocked(f'{c}.author_id')}"
        f" AND {c}.audience_restriction = 'adults_only' AND NOT :viewer_adult"
        f" AND {c}.author_id <> :viewer"
    )


VIEWER_ADULT = "SELECT age_band = '18_plus' AND NOT age_review_lock FROM users WHERE id = :viewer"
