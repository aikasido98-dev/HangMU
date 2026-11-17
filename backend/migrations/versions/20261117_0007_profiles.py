"""Fan profiles with the nickname and the preset avatar, and held nicknames (spec 11 §11.7).

Revision: 0007 (down: 0006)
Expand or contract step: expand (new tables). Slice 01 creates the AUTH-03 columns only (DEC-060);
slice 02 adds bio, interests, visibility and the uploaded avatar.
PII: user_profiles.nickname is public to signed-in users (HM-PROF-102, C2); no other personal data.
"""

from alembic import op

revision = "0007"
down_revision = "0006"
branch_labels = None
depends_on = None

UPGRADE = [
    """CREATE TABLE user_profiles (
         user_id uuid PRIMARY KEY REFERENCES users (id),
         nickname text NOT NULL CHECK (char_length(nickname) BETWEEN 1 AND 64),
         nickname_normalized text NOT NULL,
         avatar_preset text NOT NULL,
         version integer NOT NULL CHECK (version >= 1),
         nickname_changed_at timestamptz,
         created_at timestamptz NOT NULL,
         updated_at timestamptz NOT NULL,
         CONSTRAINT uq_user_profiles_nickname UNIQUE (nickname_normalized)
       )""",
    # A changed nickname is held for prof.nickname.release_days; only its last owner may take it
    # back meanwhile (HM-PROF-107). Reserved names live in config (prof.nickname.reserved, DEC-061).
    """CREATE TABLE nickname_reservations (
         nickname_normalized text PRIMARY KEY,
         reason text NOT NULL CHECK (reason IN ('reserved_list', 'released_hold')),
         held_until timestamptz,
         released_by uuid REFERENCES users (id),
         CONSTRAINT ck_nickname_reservations_hold
           CHECK (reason <> 'released_hold' OR (held_until IS NOT NULL AND released_by IS NOT NULL))
       )""",
    "REVOKE ALL ON user_profiles, nickname_reservations FROM PUBLIC",
    "GRANT SELECT, INSERT, UPDATE, DELETE ON user_profiles, nickname_reservations TO hangmu_app",
]

DOWNGRADE = ["DROP TABLE nickname_reservations, user_profiles"]


def upgrade() -> None:
    for statement in UPGRADE:
        op.execute(statement)


def downgrade() -> None:
    for statement in DOWNGRADE:
        op.execute(statement)
