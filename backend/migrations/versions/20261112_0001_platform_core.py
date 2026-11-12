"""Platform tables shared by every module.

Revision: 0001 (down: none)
Spec references: 03 §3.5 (outbox), §3.6 (DDL rules, shared tables, append-only audit),
§3.7 (config);
P-G G.1 HM-DATA-206…212, G.3 (outbox_events, consumer_inbox, idempotency_keys);
19 §19.7 (audit_logs, audit_seals — supersede P-G G.3 audit_logs).
Expand or contract step: expand (new objects only).
"""

from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None

UPGRADE = [
    "CREATE SCHEMA IF NOT EXISTS legal",
    "CREATE SCHEMA IF NOT EXISTS analytics",
    "CREATE SCHEMA IF NOT EXISTS kb",
    # Group role granted to the runtime login users (created by infra, not by migrations).
    """DO $$ BEGIN
         IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'hangmu_app') THEN
           CREATE ROLE hangmu_app NOLOGIN;
         END IF;
       END $$""",
    """CREATE FUNCTION forbid_modification() RETURNS trigger LANGUAGE plpgsql AS $$
       BEGIN
         RAISE EXCEPTION '% on % is not allowed: append-only table', TG_OP, TG_TABLE_NAME
           USING ERRCODE = 'insufficient_privilege';
       END $$""",
    """CREATE TABLE outbox_events (
         id uuid PRIMARY KEY,
         event_type text NOT NULL,
         event_version smallint NOT NULL DEFAULT 1,
         aggregate_type text NOT NULL,
         aggregate_id uuid NOT NULL,
         payload jsonb NOT NULL,
         dedupe_key text NOT NULL UNIQUE,
         status text NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'published', 'dead')),
         attempts integer NOT NULL DEFAULT 0,
         last_error text,
         available_at timestamptz NOT NULL DEFAULT now(),
         created_at timestamptz NOT NULL DEFAULT now(),
         published_at timestamptz
       )""",
    "CREATE INDEX ix_outbox_pending ON outbox_events (available_at, id) WHERE status = 'pending'",
    """CREATE TABLE consumer_inbox (
         consumer text NOT NULL,
         event_id uuid NOT NULL,
         processed_at timestamptz NOT NULL DEFAULT now(),
         PRIMARY KEY (consumer, event_id)
       )""",
    """CREATE TABLE idempotency_keys (
         scope_key text NOT NULL,
         route text NOT NULL,
         key uuid NOT NULL,
         request_hash bytea NOT NULL,
         status text NOT NULL CHECK (status IN ('in_progress', 'completed')),
         response_status smallint,
         response_body jsonb,
         created_at timestamptz NOT NULL DEFAULT now(),
         expires_at timestamptz NOT NULL,
         PRIMARY KEY (scope_key, route, key)
       )""",
    "CREATE INDEX ix_idem_expiry ON idempotency_keys (expires_at)",
    """CREATE TABLE audit_logs (
         id uuid PRIMARY KEY,
         occurred_at timestamptz NOT NULL,
         actor_type text NOT NULL CHECK (actor_type IN ('user', 'staff', 'system')),
         actor_id uuid,
         actor_roles text[],
         action text NOT NULL,
         target_type text,
         target_id text,
         result text NOT NULL CHECK (result IN ('success', 'denied', 'failed')),
         reason_code text,
         reason_note text,
         changes jsonb,
         request_id uuid,
         session_id uuid,
         approval_id uuid,
         row_hash bytea NOT NULL
       )""",
    "CREATE INDEX ix_audit_target ON audit_logs (target_type, target_id, occurred_at)",
    "CREATE INDEX ix_audit_actor ON audit_logs (actor_id, occurred_at)",
    "CREATE INDEX ix_audit_action ON audit_logs (action, occurred_at)",
    """CREATE TABLE audit_seals (
         hour_start timestamptz PRIMARY KEY,
         row_count integer NOT NULL,
         root_hash bytea NOT NULL,
         prev_root_hash bytea,
         object_key text NOT NULL,
         sealed_at timestamptz NOT NULL,
         last_verified_at timestamptz,
         verify_status text NOT NULL CHECK (verify_status IN ('ok', 'mismatch', 'pending'))
       )""",
    """CREATE TRIGGER audit_logs_append_only BEFORE UPDATE OR DELETE ON audit_logs
       FOR EACH ROW EXECUTE FUNCTION forbid_modification()""",
    """CREATE TRIGGER audit_logs_no_truncate BEFORE TRUNCATE ON audit_logs
       FOR EACH STATEMENT EXECUTE FUNCTION forbid_modification()""",
    # Seals are append-only except the daily verification result (ASM-389).
    """CREATE FUNCTION audit_seals_verification_only() RETURNS trigger LANGUAGE plpgsql AS $$
       BEGIN
         IF (NEW.hour_start, NEW.row_count, NEW.root_hash, NEW.prev_root_hash, NEW.object_key,
             NEW.sealed_at) IS DISTINCT FROM (OLD.hour_start, OLD.row_count, OLD.root_hash,
             OLD.prev_root_hash, OLD.object_key, OLD.sealed_at) THEN
           RAISE EXCEPTION 'audit_seals: only last_verified_at and verify_status may change'
             USING ERRCODE = 'insufficient_privilege';
         END IF;
         RETURN NEW;
       END $$""",
    """CREATE TRIGGER audit_seals_update BEFORE UPDATE ON audit_seals
       FOR EACH ROW EXECUTE FUNCTION audit_seals_verification_only()""",
    """CREATE TRIGGER audit_seals_no_delete BEFORE DELETE ON audit_seals
       FOR EACH ROW EXECUTE FUNCTION forbid_modification()""",
    """CREATE TRIGGER audit_seals_no_truncate BEFORE TRUNCATE ON audit_seals
       FOR EACH STATEMENT EXECUTE FUNCTION forbid_modification()""",
    """CREATE TABLE config_entries (
         key text PRIMARY KEY,
         value jsonb NOT NULL,
         version integer NOT NULL DEFAULT 1,
         updated_at timestamptz NOT NULL DEFAULT now()
       )""",
    """REVOKE ALL ON outbox_events, consumer_inbox, idempotency_keys, audit_logs, audit_seals,
       config_entries FROM PUBLIC""",
    "GRANT USAGE ON SCHEMA public TO hangmu_app",
    """GRANT SELECT, INSERT, UPDATE, DELETE ON outbox_events, consumer_inbox, idempotency_keys,
       config_entries TO hangmu_app""",
    "GRANT SELECT, INSERT ON audit_logs, audit_seals TO hangmu_app",
    "GRANT UPDATE (last_verified_at, verify_status) ON audit_seals TO hangmu_app",
]

DOWNGRADE = [
    "DROP TABLE config_entries, audit_seals, audit_logs, idempotency_keys, consumer_inbox, "
    "outbox_events",
    "DROP FUNCTION audit_seals_verification_only()",
    "DROP FUNCTION forbid_modification()",
    "DROP SCHEMA kb",
    "DROP SCHEMA analytics",
    "DROP SCHEMA legal",
]


def upgrade() -> None:
    for statement in UPGRADE:
        op.execute(statement)


def downgrade() -> None:
    for statement in DOWNGRADE:
        op.execute(statement)
