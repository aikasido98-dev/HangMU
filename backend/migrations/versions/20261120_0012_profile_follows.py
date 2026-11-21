"""The rest of the fan profile, follows, profile counters and blocks (spec 11 §11.7, 18 §18.7,
DEC-064).

Revision: 0012 (down: 0011)
Expand or contract step: expand (new columns, new tables). The new columns keep safe constant
defaults (`followers` for the five fields, `public` for follow lists and stats as for every age), so
code still running without them during a rolling deploy can insert profiles (P-G G.9); existing
profiles of members from 18 are then set to `public` (DEC-064 item 1). The JSON check is added
NOT VALID, then validated. Tables are small before launch, so the backfill is one statement.
PII (20 §20.3.4): profile text and fan-since year (C1/C3) are shown per `field_visibility`;
follows and blocks (C3) are deleted with the account (slice 07); counters hold counts only.
Retention: `user_blocks` rows with `removed_at` set are deleted after 30 days (18 §18.7, slice 05).
"""

from alembic import op

revision = "0012"
down_revision = "0011"
branch_labels = None
depends_on = None

LEVELS = "'public', 'followers', 'private'"
FIELDS = ("bio", "favorite_player_text", "favorite_era_text", "favorite_topics_text")
KEYS = (*FIELDS, "fan_since_year")


def _visibility(level: str) -> str:
    pairs = ", ".join(f'"{key}": "{level}"' for key in KEYS)
    return '{"v": 1, ' + pairs + "}"


# Sanity ceilings only: the limits are prof.bio.max_chars and prof.favorite_text.max_chars, which
# ADM-08 may change without a migration (DEC-064 item 6).
_TEXT = ",".join(
    f" ADD COLUMN {name} text CHECK (char_length({name}) <= {1000 if name == 'bio' else 200})"
    for name in FIELDS
)
_KEYS = ", ".join(f"'{key}'" for key in KEYS)

UPGRADE = [
    f"ALTER TABLE user_profiles{_TEXT},"
    " ADD COLUMN fan_since_year smallint CHECK (fan_since_year > 0),"
    f" ADD COLUMN field_visibility jsonb NOT NULL DEFAULT '{_visibility('followers')}',"
    " ADD COLUMN follow_lists_visibility text NOT NULL DEFAULT 'public'"
    f"   CHECK (follow_lists_visibility IN ({LEVELS})),"
    " ADD COLUMN pred_stats_visibility text NOT NULL DEFAULT 'public'"
    f"   CHECK (pred_stats_visibility IN ({LEVELS}))",
    "ALTER TABLE user_profiles ADD CONSTRAINT ck_user_profiles_field_visibility CHECK ("
    "   jsonb_typeof(field_visibility) = 'object' AND field_visibility -> 'v' = '1'"
    f"   AND field_visibility ?& ARRAY[{_KEYS}]"
    '''   AND NOT jsonb_path_exists(field_visibility, '$.* ? (@.type() != "number"'''
    """     && !(@ == "public" || @ == "followers" || @ == "private"))')) NOT VALID""",
    "ALTER TABLE user_profiles VALIDATE CONSTRAINT ck_user_profiles_field_visibility",
    # Members from 18 start at `public`; an unknown band stays at `followers`, to be safe.
    f"UPDATE user_profiles p SET field_visibility = '{_visibility('public')}'"  # noqa: S608
    " FROM users u WHERE u.id = p.user_id AND u.age_band = '18_plus'",
    """CREATE TABLE follows (
         follower_id uuid NOT NULL REFERENCES users (id),
         followee_id uuid NOT NULL REFERENCES users (id),
         created_at timestamptz NOT NULL,
         PRIMARY KEY (follower_id, followee_id),
         CONSTRAINT ck_follows_not_self CHECK (follower_id <> followee_id)
       )""",
    # Newest first, by cursor (PROF-04): followers of a user, and the users someone follows.
    "CREATE INDEX ix_follows_followee ON follows (followee_id, created_at, follower_id)",
    "CREATE INDEX ix_follows_follower ON follows (follower_id, created_at, followee_id)",
    # Updated in the transaction that changes `follows` (11 §11.3 rule 5); posts come in slice 04.
    """CREATE TABLE profile_counters (
         user_id uuid PRIMARY KEY REFERENCES users (id),
         followers_count integer NOT NULL DEFAULT 0 CHECK (followers_count >= 0),
         following_count integer NOT NULL DEFAULT 0 CHECK (following_count >= 0),
         posts_count integer NOT NULL DEFAULT 0 CHECK (posts_count >= 0)
       )""",
    "INSERT INTO profile_counters (user_id) SELECT user_id FROM user_profiles",
    # One row per block (A → B), checked both ways; slice 05 writes it (18 §18.3.3, DEC-064 item 5).
    """CREATE TABLE user_blocks (
         id uuid PRIMARY KEY,
         blocker_id uuid NOT NULL REFERENCES users (id),
         blocked_id uuid NOT NULL REFERENCES users (id),
         created_at timestamptz NOT NULL,
         removed_at timestamptz,
         CONSTRAINT ck_user_blocks_not_self CHECK (blocker_id <> blocked_id)
       )""",
    "CREATE UNIQUE INDEX uq_user_blocks_active ON user_blocks (blocker_id, blocked_id)"
    " WHERE removed_at IS NULL",
    "CREATE INDEX ix_user_blocks_blocked ON user_blocks (blocked_id) WHERE removed_at IS NULL",
    "REVOKE ALL ON follows, profile_counters, user_blocks FROM PUBLIC",
    "GRANT SELECT, INSERT, UPDATE, DELETE ON follows, profile_counters, user_blocks TO hangmu_app",
]

DOWNGRADE = [
    "DROP TABLE user_blocks, profile_counters, follows",
    "ALTER TABLE user_profiles DROP CONSTRAINT ck_user_profiles_field_visibility,"
    + ",".join(f" DROP COLUMN {name}" for name in FIELDS)
    + ", DROP COLUMN fan_since_year, DROP COLUMN field_visibility,"
    " DROP COLUMN follow_lists_visibility, DROP COLUMN pred_stats_visibility",
]


def upgrade() -> None:
    for statement in UPGRADE:
        op.execute(statement)


def downgrade() -> None:
    for statement in DOWNGRADE:
        op.execute(statement)
