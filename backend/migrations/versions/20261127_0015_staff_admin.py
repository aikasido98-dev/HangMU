"""Staff, their keys, sessions and invites; roles and the permission matrix; approvals and the
history of config changes (spec 19 §19.3, §19.7; DEC-067).

Revision: 0015 (down: 0014)
Expand or contract step: expand (new tables).
`role_permissions` holds the whole matrix of 19.3.2, the permissions of later slices too, and only a
migration changes it (CR, HM-ADM-201). A condition is a JSON object the owning service reads; a cell
with a plain tick has none. `config_changes` is append-only like `audit_logs` (19.7).
Beyond the DDL of 19.7 (DEC-067 items 3, 4, 6): `staff_sessions.token_hash`, so the database never
holds a usable token; one-time WebAuthn challenges; the failed sign-ins of S7; invites made by
`hangmu-admin bootstrap` have no approval (S13). `legal_metric_snapshots` comes with slice 16.
PII (20 §20.3.4): staff email and session IPs are personal data of staff (19.10); sessions are kept
`ops.logs.security_retention_days`, the rest is kept.
"""

import json

from alembic import op

revision = "0015"
down_revision = "0014"
branch_labels = None
depends_on = None

ROLES = (
    "super_admin",
    "safety_lead",
    "moderator",
    "compliance_officer",
    "content_editor",
    "match_operator",
    "analyst",
    "tech_ops",
)
SA, SL, MOD, CO, CE, MO, AN, TO = ROLES
ALL = dict.fromkeys(ROLES)
# (a): the approver is not the requester; for SA, SL and CO targets another SA approves.
OTHER = {"approver": "not_requester", "privileged_target_needs": "super_admin"}
ADULTS = {"subject_age_band": "18_plus"}  # (d): never a minor nor a guardian (D9)

# Permission -> {role: condition}; None is a plain tick (19.3.2).
MATRIX: dict[str, dict[str, dict[str, object] | None]] = {
    "staff.read": {SA: None, CO: None},
    "staff.manage": {SA: None, CO: {"actions": ["disable"]}},
    "staff.approve": {SA: OTHER, CO: OTHER},
    "break_glass.request": {SA: None, SL: None, CO: None, TO: None},
    "break_glass.approve": {SA: None, SL: None, CO: None},
    "config.read": ALL,
    "config.request": {
        SA: None,
        SL: {"groups": ["safety"]},
        CO: {"groups": ["legal"]},
        CE: {"groups": ["ai_content"]},
        MO: {"groups": ["match"]},
        TO: {"groups": ["tech", "cost"]},
    },
    "config.approve": {
        SA: None,
        SL: {"groups": ["safety"]},
        CO: {"groups": ["legal"]},
        CE: {"groups": ["ai_content"]},
    },
    "ops.kill.stop": {SA: None, SL: {"switches": ["chat_send", "upload"]}, TO: None},
    "ops.kill.resume": {SA: None},
    "ops.jobs": {MO: {"jobs": ["match"]}, TO: None},
    "audit.read": {
        SA: None,
        SL: {"actions": ["modr.*", "room.*", "account.*", "staff.user_*"]},
        MOD: {"scope": "own_cases"},
        CO: None,
        CE: {"actions": ["ai.*"]},
        MO: {"actions": ["match.*", "pred.*"]},
        TO: {"actions": ["config.*", "ops.*", "staff.login*", "match.*"]},
    },
    "audit.export": {SA: None, CO: None},
    "dashboard.view": ALL,
    "legal.thresholds.view": {SA: None, CO: None, AN: None},
    "minr.dashboard.view": {SA: None, SL: None, CO: None, AN: None},
    "user.read": {SL: None, MOD: None, CO: None},
    "user.search.phone": {SL: ADULTS, CO: None},
    "user.pii.reveal": {
        SL: {"fields": ["phone"], **ADULTS},
        CO: {"fields": "all", "needs_one_of": ["legal_request_id", "dsr_request_id"]},
    },
    "user.session.revoke": {SA: {"reason_code": "security"}, SL: None, MOD: None},
    "user.support.request": {SL: None},
    "user.support.approve": {SL: OTHER, CO: OTHER},
    "user.age_review.resolve": {SL: None},
    "minr.guardian.read": {SL: None, CO: None},
    "minr.guardian.change.request": {SL: None},
    "minr.guardian.change.approve": {CO: OTHER},
    "beta.invite.manage": {SA: None},
    "review_account.manage": {SA: None},
    "modr.case.read": {SL: None, MOD: None, CO: {"needs": "legal_request_id"}},
    "modr.case.update": {SL: None, MOD: None},
    "modr.action.create": {
        SL: None,
        MOD: {"except": ["ban"]},
        CO: {"only": ["hide_content", "remove_content"], "needs": "legal_request_id"},
    },
    "modr.action.ban": {SL: None, MOD: {"propose_only": True}},
    "modr.action.unban": {SL: None, MOD: {"propose_only": True}},
    "modr.ban.approve": {SL: OTHER},
    "modr.action.revoke": {SL: None, MOD: {"per": "18_MODR"}},
    "modr.appeal.decide": {SL: None, MOD: {"except_severity": ["S0", "S1"], "own": False}},
    "modr.content.read": {SL: None, MOD: None, CO: None},
    "modr.reporter.reveal": {SL: None, MOD: {"reason_required": True}, CO: None},
    "modr.premod.decide": {SL: None, MOD: None},
    "modr.evidence.open": {SL: None, CO: None},
    "legal.request.read": {SL: None, CO: None},
    "legal.request.manage": {SL: {"only": ["execute_removal"]}, CO: None},
    "legal.disclosure.request": {CO: None},
    "legal.disclosure.approve": {SA: None, SL: None},
    "dsr.manage": {CO: None},
    "legal.vault.read": {CO: None},
    "room.manage": {SA: None, SL: None},
    "room.moderate": {SL: None, MOD: {"rooms": "assigned"}},
    "match.read": {SA: None, MO: None, TO: None},
    "match.ops": {MO: None, TO: None},
    "match.result.confirm": {MO: {"entered_by": "someone_else"}},
    "match.manual.manage": {MO: None},
    "match.override.request": {MO: None},
    "match.override.approve": {SA: None, MO: None},
    "pred.ops.read": {SA: None, MO: None, TO: None},
    "pred.ops.propose": {MO: None},
    "pred.ops.approve": {SA: None},
    "pred.rule.manage": {MO: None},
    "pred.season.manage": {MO: None},
    "pred.rule.approve": {SA: None},
    "pred.integrity.review": {SL: None, MOD: None},
    "ai.kb.author": {SA: None, CE: None},
    "ai.kb.review": {SA: None, CE: None},
    "ai.feedback.triage": {
        SL: {"kinds": ["inappropriate"]},
        MOD: {"kinds": ["inappropriate"]},
        CE: None,
    },
    "ai.ops.view": {SA: None, CE: None, AN: None, TO: None},
}


def _literal(value: str) -> str:
    return "'" + value.replace("'", "''") + "'"


def _seed() -> str:
    rows = []
    for permission, cells in MATRIX.items():
        for role, condition in cells.items():
            assert role in ROLES, role
            shown = "NULL" if condition is None else f"{_literal(json.dumps(condition))}::jsonb"
            rows.append(f"({_literal(role)}, {_literal(permission)}, {shown})")
    return "INSERT INTO role_permissions (role_code, permission, condition) VALUES\n" + ",\n".join(
        rows
    )


ROLE_CHECK = ", ".join(_literal(role) for role in ROLES)
APPROVAL_TYPES = (
    "'config_change', 'staff_invite', 'role_grant', 'staff_enable', 'staff_mfa_reset',"
    " 'break_glass', 'account_recovery', 'phone_change_assist', 'birth_date_age_up',"
    " 'legal_disclosure', 'modr_ban', 'modr_evidence_open', 'guardian_change', 'guardian_unlink'"
)
STAFF_TABLES = (
    "staff_users, staff_webauthn_credentials, staff_invites, staff_sessions,"
    " staff_webauthn_challenges, staff_login_failures, staff_role_assignments, approvals"
)

UPGRADE = [
    """CREATE TABLE staff_users (
         id uuid PRIMARY KEY,
         email_normalized text NOT NULL UNIQUE,
         display_name text NOT NULL CHECK (char_length(display_name) BETWEEN 1 AND 80),
         status text NOT NULL
           CHECK (status IN ('invited', 'active', 'disabled', 'expired', 'sealed')),
         is_break_glass boolean NOT NULL DEFAULT false,
         declared_user_id uuid,
         mfa_enrolled_at timestamptz,
         last_login_at timestamptz,
         disabled_at timestamptz,
         disabled_reason text,
         created_by uuid REFERENCES staff_users (id),
         created_at timestamptz NOT NULL,
         version integer NOT NULL DEFAULT 1,
         CHECK (NOT is_break_glass OR status IN ('sealed', 'active'))
       )""",
    """CREATE TABLE staff_webauthn_credentials (
         id uuid PRIMARY KEY,
         staff_id uuid NOT NULL REFERENCES staff_users (id),
         credential_id bytea NOT NULL UNIQUE,
         public_key bytea NOT NULL,
         sign_count bigint NOT NULL,
         aaguid uuid,
         transports text[],
         label text,
         created_at timestamptz NOT NULL,
         last_used_at timestamptz,
         revoked_at timestamptz
       )""",
    "CREATE INDEX ix_staff_credentials_staff ON staff_webauthn_credentials (staff_id)"
    " WHERE revoked_at IS NULL",
    """CREATE TABLE staff_invites (
         id uuid PRIMARY KEY,
         staff_id uuid NOT NULL REFERENCES staff_users (id),
         token_hash bytea NOT NULL UNIQUE,
         activation_code_hash bytea NOT NULL,
         failed_attempts smallint NOT NULL DEFAULT 0,
         expires_at timestamptz NOT NULL,
         used_at timestamptz,
         cancelled_at timestamptz,
         approval_id uuid
       )""",
    """CREATE TABLE staff_sessions (
         id uuid PRIMARY KEY,
         staff_id uuid NOT NULL REFERENCES staff_users (id),
         token_hash bytea NOT NULL UNIQUE,
         created_at timestamptz NOT NULL,
         last_activity_at timestamptz NOT NULL,
         last_auth_at timestamptz NOT NULL,
         expires_at timestamptz NOT NULL,
         revoked_at timestamptz,
         revoke_reason text,
         ip inet NOT NULL,
         user_agent_hash bytea
       )""",
    "CREATE INDEX ix_staff_sessions_open ON staff_sessions (staff_id) WHERE revoked_at IS NULL",
    """CREATE TABLE staff_webauthn_challenges (
         id uuid PRIMARY KEY,
         purpose text NOT NULL CHECK (purpose IN ('sign_in', 'step_up', 'register')),
         staff_id uuid REFERENCES staff_users (id),
         session_id uuid REFERENCES staff_sessions (id),
         challenge bytea NOT NULL UNIQUE,
         created_at timestamptz NOT NULL,
         expires_at timestamptz NOT NULL,
         used_at timestamptz
       )""",
    """CREATE TABLE staff_login_failures (
         id uuid PRIMARY KEY,
         credential_id bytea,
         ip inet NOT NULL,
         failed_at timestamptz NOT NULL
       )""",
    "CREATE INDEX ix_staff_login_failures ON staff_login_failures (ip, credential_id, failed_at)",
    """CREATE TABLE role_permissions (
         role_code text NOT NULL,
         permission text NOT NULL,
         condition jsonb,
         PRIMARY KEY (role_code, permission)
       )""",
    _seed(),
    f"""CREATE TABLE staff_role_assignments (
         id uuid PRIMARY KEY,
         staff_id uuid NOT NULL REFERENCES staff_users (id),
         role_code text NOT NULL CHECK (role_code IN ({ROLE_CHECK})),
         scope jsonb,
         granted_by uuid NOT NULL REFERENCES staff_users (id),
         approved_by uuid REFERENCES staff_users (id),
         approval_id uuid,
         granted_at timestamptz NOT NULL,
         revoked_at timestamptz,
         revoked_by uuid REFERENCES staff_users (id),
         revoke_reason text,
         CHECK (granted_by <> staff_id),
         CHECK (approved_by IS NULL OR approved_by NOT IN (staff_id, granted_by))
       )""",
    "CREATE UNIQUE INDEX uq_staff_role_active ON staff_role_assignments (staff_id, role_code)"
    " WHERE revoked_at IS NULL",
    f"""CREATE TABLE approvals (
         id uuid PRIMARY KEY,
         type text NOT NULL CHECK (type IN ({APPROVAL_TYPES})),
         target_type text NOT NULL,
         target_id text NOT NULL,
         payload jsonb NOT NULL,
         payload_hash bytea NOT NULL,
         evidence_ref text,
         requested_by uuid NOT NULL REFERENCES staff_users (id),
         requested_at timestamptz NOT NULL,
         reason_code text NOT NULL,
         reason_note text,
         status text NOT NULL
           CHECK (status IN ('pending', 'applied', 'failed', 'rejected', 'cancelled', 'expired')),
         decided_by uuid REFERENCES staff_users (id),
         decided_at timestamptz,
         decision_note text,
         failure_code text,
         expires_at timestamptz NOT NULL,
         CHECK (decided_by IS NULL OR decided_by <> requested_by)
       )""",
    "CREATE UNIQUE INDEX uq_approval_pending ON approvals (type, target_type, target_id)"
    " WHERE status = 'pending'",
    "CREATE INDEX ix_approval_queue ON approvals (status, type, expires_at)",
    """CREATE TABLE config_changes (
         id uuid PRIMARY KEY,
         key text NOT NULL,
         old_value jsonb,
         new_value jsonb NOT NULL,
         from_version integer NOT NULL,
         to_version integer NOT NULL,
         change_approval text NOT NULL CHECK (change_approval IN ('single', 'dual', 'kill_switch')),
         requested_by uuid NOT NULL,
         approved_by uuid,
         approval_id uuid,
         reason_code text NOT NULL,
         evidence_ref text,
         applied_at timestamptz NOT NULL
       )""",
    "CREATE INDEX ix_config_changes_key ON config_changes (key, applied_at DESC)",
    """CREATE TRIGGER config_changes_append_only BEFORE UPDATE OR DELETE ON config_changes
       FOR EACH ROW EXECUTE FUNCTION forbid_modification()""",
    """CREATE TRIGGER config_changes_no_truncate BEFORE TRUNCATE ON config_changes
       FOR EACH STATEMENT EXECUTE FUNCTION forbid_modification()""",
    f"REVOKE ALL ON {STAFF_TABLES}, role_permissions, config_changes FROM PUBLIC",
    f"GRANT SELECT, INSERT, UPDATE ON {STAFF_TABLES} TO hangmu_app",
    "GRANT DELETE ON staff_webauthn_challenges, staff_login_failures TO hangmu_app",
    "GRANT SELECT ON role_permissions TO hangmu_app",
    "GRANT SELECT, INSERT ON config_changes TO hangmu_app",
]

DOWNGRADE = [
    "DROP TABLE config_changes, approvals, staff_role_assignments, role_permissions,"
    " staff_login_failures, staff_webauthn_challenges, staff_sessions, staff_invites,"
    " staff_webauthn_credentials, staff_users",
]


def upgrade() -> None:
    for statement in UPGRADE:
        op.execute(statement)


def downgrade() -> None:
    for statement in DOWNGRADE:
        op.execute(statement)
