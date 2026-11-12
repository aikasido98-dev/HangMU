"""Accounts, OTP challenges, sessions, refresh tokens, beta invites and the login log.

Revision: 0003 (down: 0002)
Spec references: 10 §10.7 (tables, retention), §10.3, §10.4 (states); 22.13 (age_band, guardian
columns); 20 §20 bảng lưu giữ (sessions, IPs and login log in the legal store, Compliance Officer
only); P-G G.1 (UUIDv7, timestamptz, text + CHECK); DEC-060 (phone_e164 plain and unique; legal
name and birth date encrypted by the app).
Expand or contract step: expand (new objects only).
PII: users.phone_e164 (C3), full_name_enc and birth_date_enc (C3, encrypted), legal.login_events.ip
(C3); hashes only in otp_challenges.
"""

from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None

AGE_BANDS = "'unknown', 'under_13', '13_15', '16_17', '18_plus'"
SCOPES = "'pending', 'user', 'limited.suspended', 'limited.deletion', 'guardian'"
REVOKE_REASONS = (
    "'logout', 'logout_others', 'logout_all', 'admin', 'suspend', 'deletion_request',"
    " 'refresh_reuse', 'phone_changed', 'owner_rejected', 'session_limit', 'age_band_changed'"
)

UPGRADE = [
    f"""CREATE TABLE users (
         id uuid PRIMARY KEY,
         phone_e164 text CHECK (phone_e164 ~ '^[+]84[0-9]{{9}}$'),
         full_name_enc text,
         birth_date_enc text,
         age_band text NOT NULL DEFAULT 'unknown' CHECK (age_band IN ({AGE_BANDS})),
         age_band_source text
           CHECK (age_band_source IN ('self_declared', 'guardian_declared', 'staff_corrected')),
         login_guardian_id uuid,  -- FK to guardians arrives with chapter 22 (slice 17)
         guardian_pending_lock boolean NOT NULL DEFAULT false,
         status text NOT NULL DEFAULT 'pending_verification' CHECK (status IN
           ('pending_verification', 'active', 'restricted', 'suspended', 'deleted')),
         status_reason text,  -- e.g. owner_unverified (10.3 mục 8)
         age_review_lock boolean NOT NULL DEFAULT false,
         deletion_requested_at timestamptz,
         deletion_scheduled_for timestamptz,
         pseudonymized_at timestamptz,
         last_active_at timestamptz,
         activated_at timestamptz,
         created_at timestamptz NOT NULL
       )""",
    "CREATE UNIQUE INDEX uq_users_phone ON users (phone_e164) WHERE status <> 'deleted'",
    "CREATE INDEX ix_users_pending ON users (created_at) WHERE status = 'pending_verification'",
    """CREATE TABLE beta_invites (
         id uuid PRIMARY KEY,
         code_hash text NOT NULL CONSTRAINT uq_beta_invites_code_hash UNIQUE,
         max_uses integer NOT NULL CHECK (max_uses > 0),
         used_count integer NOT NULL DEFAULT 0 CHECK (used_count BETWEEN 0 AND max_uses),
         expires_at timestamptz,
         created_by uuid,  -- staff_users arrives with chapter 19 (slice 03)
         created_at timestamptz NOT NULL
       )""",
    """CREATE TABLE otp_challenges (
         id uuid PRIMARY KEY,
         phone_hash text NOT NULL,
         purpose text NOT NULL
           CHECK (purpose IN ('login', 'phone_change_new', 'phone_change_old', 'reauth')),
         code_hmac text NOT NULL,
         attempts smallint NOT NULL DEFAULT 0 CHECK (attempts >= 0),
         status text NOT NULL DEFAULT 'pending'
           CHECK (status IN ('pending', 'verified', 'expired', 'locked', 'superseded')),
         sent_via text,
         provider_message_id text,
         invite_id uuid REFERENCES beta_invites (id),
         installation_id uuid NOT NULL,
         ip_hash text,
         expires_at timestamptz NOT NULL,
         verified_at timestamptz,
         created_at timestamptz NOT NULL
       )""",
    "CREATE INDEX ix_otp_challenges_phone ON otp_challenges (phone_hash, created_at)",
    "CREATE INDEX ix_otp_challenges_created ON otp_challenges (created_at)",  # deleted after 24 h
    f"""CREATE TABLE sessions (
         id uuid PRIMARY KEY,
         user_id uuid NOT NULL REFERENCES users (id),
         installation_id uuid NOT NULL,
         platform text NOT NULL CHECK (platform IN ('ios', 'android')),
         device_model text,
         os_version text,
         app_version text NOT NULL,
         scope text NOT NULL CHECK (scope IN ({SCOPES})),
         created_at timestamptz NOT NULL,
         last_seen_at timestamptz NOT NULL,
         absolute_expires_at timestamptz NOT NULL,
         revoked_at timestamptz,
         revoke_reason text CHECK (revoke_reason IN ({REVOKE_REASONS})),
         CONSTRAINT ck_sessions_revoked CHECK ((revoked_at IS NULL) = (revoke_reason IS NULL))
       )""",
    "CREATE INDEX ix_sessions_user ON sessions (user_id, revoked_at)",
    """CREATE TABLE refresh_tokens (
         id uuid PRIMARY KEY,
         session_id uuid NOT NULL REFERENCES sessions (id),
         token_hash text NOT NULL CONSTRAINT uq_refresh_tokens_token_hash UNIQUE,
         family_id uuid NOT NULL,
         replaced_by uuid REFERENCES refresh_tokens (id),
         used_at timestamptz,
         expires_at timestamptz NOT NULL,
         created_at timestamptz NOT NULL
       )""",
    "CREATE INDEX ix_refresh_tokens_session ON refresh_tokens (session_id)",
    # Legal store: no FK on purpose (HM-DATA-209), the record outlives the account.
    """CREATE TABLE legal.login_events (
         id uuid PRIMARY KEY,
         user_id uuid NOT NULL,
         session_id uuid,
         event text NOT NULL CHECK (event IN ('login', 'logout', 'refresh_reuse')),
         ip inet,
         occurred_at timestamptz NOT NULL
       )""",
    "CREATE INDEX ix_login_events_user ON legal.login_events (user_id, occurred_at)",
    "CREATE INDEX ix_login_events_occurred ON legal.login_events (occurred_at)",
    """CREATE TRIGGER login_events_append_only BEFORE UPDATE ON legal.login_events
       FOR EACH ROW EXECUTE FUNCTION forbid_modification()""",
    """REVOKE ALL ON users, beta_invites, otp_challenges, sessions, refresh_tokens,
       legal.login_events FROM PUBLIC""",
    """GRANT SELECT, INSERT, UPDATE, DELETE ON users, beta_invites, otp_challenges, sessions,
       refresh_tokens TO hangmu_app""",
    "GRANT USAGE ON SCHEMA legal TO hangmu_app",
    "GRANT INSERT ON legal.login_events TO hangmu_app",  # read by the Compliance Officer only
]

DOWNGRADE = [
    "DROP TABLE legal.login_events",
    "DROP TABLE refresh_tokens, sessions, otp_challenges, beta_invites, users",
    "REVOKE USAGE ON SCHEMA legal FROM hangmu_app",
]


def upgrade() -> None:
    for statement in UPGRADE:
        op.execute(statement)


def downgrade() -> None:
    for statement in DOWNGRADE:
        op.execute(statement)
