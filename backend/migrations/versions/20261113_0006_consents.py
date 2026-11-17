"""Legal documents and the consent log (spec 20 §20.3.1, §20.3.2, §20.7; HM-LEGAL-008).

Revision: 0006 (down: 0005)
Expand or contract step: expand (new tables).
PII: user_consents links a user to consent decisions (C3; kept per 20.3.4, append-only);
legal_documents holds no personal data.
"""

from alembic import op

revision = "0006"
down_revision = "0005"
branch_labels = None
depends_on = None

DOC_TYPES = (
    "'terms', 'community_standards', 'privacy', 'child_safety', 'privacy_guardian',"
    " 'privacy_child', 'game_info', 'operator_info', 'prediction_rules', 'ai_notice'"
)
CONSENT_TYPES = (
    "'terms', 'community_standards', 'privacy_notice', 'analytics', 'ai_third_party',"
    " 'dm_processing'"
)

UPGRADE = [
    f"""CREATE TABLE legal_documents (
         id uuid PRIMARY KEY,
         doc_type text NOT NULL CHECK (doc_type IN ({DOC_TYPES})),
         version_major integer NOT NULL CHECK (version_major >= 1),
         version_minor integer NOT NULL CHECK (version_minor >= 0),
         content_md text NOT NULL,
         content_hash text NOT NULL,
         effective_at timestamptz NOT NULL,
         approved_by uuid,  -- staff_users arrives with chapter 19 (slice 03)
         created_at timestamptz NOT NULL,
         CONSTRAINT uq_legal_documents_version UNIQUE (doc_type, version_major, version_minor)
       )""",
    "CREATE INDEX ix_legal_documents_current ON legal_documents (doc_type, effective_at DESC)",
    f"""CREATE TABLE user_consents (
         id uuid PRIMARY KEY,
         user_id uuid NOT NULL REFERENCES users (id),
         consent_type text NOT NULL CHECK (consent_type IN ({CONSENT_TYPES})),
         action text NOT NULL CHECK (action IN ('grant', 'withdraw')),
         document_version text,
         document_hash text,
         surface text,
         app_version text,
         locale text,
         occurred_at timestamptz NOT NULL
       )""",
    "CREATE INDEX ix_user_consents_user ON user_consents (user_id, consent_type, occurred_at DESC)",
    # Never edited; rows leave only through retention, the legal store move on deletion (20.3.4)
    # and the purge of abandoned pending accounts (10 §10.3 mục 10).
    """CREATE TRIGGER user_consents_append_only BEFORE UPDATE ON user_consents
       FOR EACH ROW EXECUTE FUNCTION forbid_modification()""",
    # A published text never changes (its hash is in the consent log): a new text is a new row.
    "REVOKE ALL ON legal_documents, user_consents FROM PUBLIC",
    "GRANT SELECT, INSERT ON legal_documents TO hangmu_app",
    "GRANT SELECT, INSERT, DELETE ON user_consents TO hangmu_app",
]

DOWNGRADE = ["DROP TABLE user_consents, legal_documents"]


def upgrade() -> None:
    for statement in UPGRADE:
        op.execute(statement)


def downgrade() -> None:
    for statement in DOWNGRADE:
        op.execute(statement)
