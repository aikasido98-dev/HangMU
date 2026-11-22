"""Posts, comments, likes, edit history and mentions (spec 12 §12.7, DEC-065).

Revision: 0014 (down: 0013)
Expand or contract step: expand (new tables, the unaccent extension).
Images (`media_objects`, `post_media`) come with the pipeline of slice 06; `media_count` stays 0.
`search_tsv` is generated now so the search of slice 15 needs no table rewrite (HM-SRCH-004); it
indexes what readers see. `body_masked` holds the masked text of a `mask` verdict while `body`
keeps the original for revisions, reports and staff (18 §18.3.4 row 7, DEC-065 item 2).
PII (20 §20.3.4): post and comment text and edit history are C1; likes and mentions are C3; all
are deleted with the account (slice 07). Deleted content is kept
`data.retention.deleted_content_days` before it is purged (slice 07).
"""

from alembic import op

revision = "0014"
down_revision = "0013"
branch_labels = None
depends_on = None

STATUSES = "'pending_moderation', 'published', 'hidden', 'removed', 'rejected', 'deleted'"
AUDIENCES = "'all', 'adults_only'"

UPGRADE = [
    "CREATE EXTENSION IF NOT EXISTS unaccent",
    """CREATE FUNCTION f_unaccent(text) RETURNS text LANGUAGE sql IMMUTABLE PARALLEL SAFE
       AS $$ SELECT public.unaccent('public.unaccent', $1) $$""",
    f"""CREATE TABLE posts (
         id uuid PRIMARY KEY,
         author_id uuid NOT NULL REFERENCES users (id),
         body text NOT NULL DEFAULT '' CHECK (char_length(body) <= 10000),
         body_masked text CHECK (char_length(body_masked) <= 10000),
         status text NOT NULL CHECK (status IN ({STATUSES})),
         has_link boolean NOT NULL DEFAULT false,
         audience_restriction text NOT NULL DEFAULT 'all'
           CHECK (audience_restriction IN ({AUDIENCES})),
         media_count smallint NOT NULL DEFAULT 0 CHECK (media_count BETWEEN 0 AND 4),
         comments_locked boolean NOT NULL DEFAULT false,
         comment_count integer NOT NULL DEFAULT 0 CHECK (comment_count >= 0),
         reaction_count integer NOT NULL DEFAULT 0 CHECK (reaction_count >= 0),
         version integer NOT NULL DEFAULT 1,
         created_at timestamptz NOT NULL,
         published_at timestamptz,
         edited_at timestamptz,
         deleted_at timestamptz,
         status_changed_at timestamptz NOT NULL,
         search_tsv tsvector GENERATED ALWAYS AS
           (to_tsvector('simple', f_unaccent(lower(COALESCE(body_masked, body))))) STORED,
         CONSTRAINT ck_posts_published_at CHECK (status <> 'published' OR published_at IS NOT NULL),
         CONSTRAINT ck_posts_not_empty CHECK (char_length(body) > 0 OR media_count > 0)
       )""",
    "CREATE INDEX ix_posts_feed ON posts (published_at DESC, id DESC) WHERE status = 'published'",
    "CREATE INDEX ix_posts_author_feed ON posts (author_id, published_at DESC, id DESC)"
    " WHERE status = 'published'",
    "CREATE INDEX ix_posts_author_all ON posts (author_id, created_at DESC, id DESC)",
    "CREATE INDEX ix_posts_search ON posts USING gin (search_tsv) WHERE status = 'published'",
    f"""CREATE TABLE comments (
         id uuid PRIMARY KEY,
         post_id uuid NOT NULL REFERENCES posts (id),
         author_id uuid NOT NULL REFERENCES users (id),
         parent_comment_id uuid REFERENCES comments (id),
         body text NOT NULL CHECK (char_length(body) BETWEEN 1 AND 4000),
         body_masked text CHECK (char_length(body_masked) <= 4000),
         status text NOT NULL CHECK (status IN ({STATUSES})),
         audience_restriction text NOT NULL DEFAULT 'all'
           CHECK (audience_restriction IN ({AUDIENCES})),
         reply_count integer NOT NULL DEFAULT 0 CHECK (reply_count >= 0),
         reaction_count integer NOT NULL DEFAULT 0 CHECK (reaction_count >= 0),
         version integer NOT NULL DEFAULT 1,
         created_at timestamptz NOT NULL,
         edited_at timestamptz,
         deleted_at timestamptz
       )""",
    "CREATE INDEX ix_comments_top ON comments (post_id, created_at, id)"
    " WHERE parent_comment_id IS NULL",
    "CREATE INDEX ix_comments_reply ON comments (parent_comment_id, created_at, id)"
    " WHERE parent_comment_id IS NOT NULL",
    "CREATE INDEX ix_comments_author ON comments (author_id, created_at)",
    # A reply answers a top-level comment of the same post: two levels only (HM-COMM-106, R3).
    """CREATE FUNCTION f_comments_parent_is_top() RETURNS trigger LANGUAGE plpgsql AS $$
       BEGIN
         IF NEW.parent_comment_id IS NOT NULL AND NOT EXISTS (
           SELECT 1 FROM comments p WHERE p.id = NEW.parent_comment_id
             AND p.parent_comment_id IS NULL AND p.post_id = NEW.post_id) THEN
           RAISE EXCEPTION 'ck_comments_two_levels: a reply answers a top-level comment'
             USING ERRCODE = 'check_violation', CONSTRAINT = 'ck_comments_two_levels';
         END IF;
         RETURN NEW;
       END $$""",
    "CREATE TRIGGER tr_comments_two_levels BEFORE INSERT OR UPDATE OF parent_comment_id, post_id"
    " ON comments FOR EACH ROW EXECUTE FUNCTION f_comments_parent_is_top()",
    """CREATE TABLE post_reactions (
         post_id uuid NOT NULL REFERENCES posts (id),
         user_id uuid NOT NULL REFERENCES users (id),
         reaction_type text NOT NULL DEFAULT 'like' CHECK (reaction_type IN ('like')),
         created_at timestamptz NOT NULL,
         PRIMARY KEY (post_id, user_id)
       )""",
    """CREATE TABLE comment_reactions (
         comment_id uuid NOT NULL REFERENCES comments (id),
         user_id uuid NOT NULL REFERENCES users (id),
         reaction_type text NOT NULL DEFAULT 'like' CHECK (reaction_type IN ('like')),
         created_at timestamptz NOT NULL,
         PRIMARY KEY (comment_id, user_id)
       )""",
    # Likers newest first, by cursor (HM-COMM-121); a member's likes for account deletion.
    "CREATE INDEX ix_post_react_list ON post_reactions (post_id, created_at, user_id)",
    "CREATE INDEX ix_comment_react_list ON comment_reactions (comment_id, created_at, user_id)",
    "CREATE INDEX ix_post_react_user ON post_reactions (user_id)",
    "CREATE INDEX ix_comment_react_user ON comment_reactions (user_id)",
    """CREATE TABLE content_revisions (
         content_type text NOT NULL CHECK (content_type IN ('post', 'comment')),
         content_id uuid NOT NULL,
         version integer NOT NULL,
         body text NOT NULL,
         edited_at timestamptz NOT NULL,
         PRIMARY KEY (content_type, content_id, version)
       )""",
    """CREATE TABLE content_mentions (
         content_type text NOT NULL CHECK (content_type IN ('post', 'comment')),
         content_id uuid NOT NULL,
         mentioned_user_id uuid NOT NULL REFERENCES users (id),
         created_at timestamptz NOT NULL,
         PRIMARY KEY (content_type, content_id, mentioned_user_id)
       )""",
    "CREATE INDEX ix_mentions_user ON content_mentions (mentioned_user_id, created_at)",
    "REVOKE ALL ON posts, comments, post_reactions, comment_reactions, content_revisions,"
    " content_mentions FROM PUBLIC",
    "GRANT SELECT, INSERT, UPDATE, DELETE ON posts, comments, post_reactions, comment_reactions,"
    " content_revisions, content_mentions TO hangmu_app",
]

DOWNGRADE = [
    "DROP TABLE content_mentions, content_revisions, comment_reactions, post_reactions,"
    " comments, posts",
    "DROP FUNCTION f_comments_parent_is_top()",
    "DROP FUNCTION f_unaccent(text)",
]


def upgrade() -> None:
    for statement in UPGRADE:
        op.execute(statement)


def downgrade() -> None:
    for statement in DOWNGRADE:
        op.execute(statement)
