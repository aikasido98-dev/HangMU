"""Tables of migration 0014: posts, comments, likes, revisions, mentions (spec 12 §12.7)."""

from collections.abc import Iterator
from datetime import UTC, datetime
from uuid import UUID, uuid7

import pytest
from sqlalchemy import Connection, create_engine, text

from .conftest import alembic
from .test_auth_schema import fails

AT = datetime(2026, 11, 21, tzinfo=UTC)
POST = (
    "INSERT INTO posts (id, author_id, body, status, published_at, created_at, status_changed_at)"
    " VALUES (:i, :a, :b, :s, :p, :t, :t)"
)
COMMENT = (
    "INSERT INTO comments (id, post_id, author_id, parent_comment_id, body, status, created_at)"
    " VALUES (:i, :p, :a, :parent, 'Hay quá', 'published', :t)"
)


@pytest.fixture
def db(fresh_database: str) -> Iterator[Connection]:
    alembic(fresh_database, "upgrade", "head")
    engine = create_engine(fresh_database)
    with engine.connect() as conn:
        author = uuid7()
        conn.execute(
            text("INSERT INTO users (id, status, created_at) VALUES (:i, 'active', :t)"),
            {"i": author, "t": AT},
        )
        conn.info["author"] = author
        yield conn
    engine.dispose()


def post(conn: Connection, body: str = "Thủ môn Đặng", status: str = "published") -> UUID:
    post_id = uuid7()
    published = AT if status == "published" else None
    params = {"i": post_id, "a": conn.info["author"], "b": body, "s": status, "p": published}
    conn.execute(text(POST), params | {"t": AT})
    return post_id


def comment(conn: Connection, post_id: UUID, parent: UUID | None = None) -> UUID:
    comment_id = uuid7()
    params = {"i": comment_id, "p": post_id, "a": conn.info["author"], "parent": parent}
    conn.execute(text(COMMENT), params | {"t": AT})
    return comment_id


def test_a_post_has_text_and_a_published_post_has_a_time(db: Connection) -> None:
    params = {"i": uuid7(), "a": db.info["author"], "t": AT}
    assert "ck_posts_not_empty" in fails(db, POST, b="", s="published", p=AT, **params)
    params["i"] = uuid7()
    assert "ck_posts_published_at" in fails(db, POST, b="x", s="published", p=None, **params)
    params["i"] = uuid7()
    assert "check" in fails(db, POST, b="x", s="draft", p=None, **params)


def test_search_text_is_lower_case_without_diacritics(db: Connection) -> None:
    post_id = post(db)
    found = db.execute(
        text("SELECT id FROM posts WHERE search_tsv @@ to_tsquery('simple', 'thu & mon & dang')")
    ).scalar_one()
    assert found == post_id


def test_comments_have_two_levels_on_one_post(db: Connection) -> None:
    first, other = post(db), post(db)
    top = comment(db, first)
    reply = comment(db, first, top)
    params = {"i": uuid7(), "p": first, "a": db.info["author"], "t": AT}
    assert "ck_comments_two_levels" in fails(db, COMMENT, parent=reply, **params)
    params = {"i": uuid7(), "p": other, "a": db.info["author"], "t": AT}
    assert "ck_comments_two_levels" in fails(db, COMMENT, parent=top, **params)


def test_one_like_per_member(db: Connection) -> None:
    post_id = post(db)
    like = "INSERT INTO post_reactions (post_id, user_id, created_at) VALUES (:p, :u, :t)"
    db.execute(text(like), {"p": post_id, "u": db.info["author"], "t": AT})
    assert "post_reactions_pkey" in fails(db, like, p=post_id, u=db.info["author"], t=AT)


def test_downgrade_and_upgrade_again(fresh_database: str) -> None:
    alembic(fresh_database, "upgrade", "head")
    alembic(fresh_database, "downgrade", "0013")
    alembic(fresh_database, "upgrade", "head")
