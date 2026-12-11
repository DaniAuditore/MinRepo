"""Store certified history independently of editable version revisions."""

from alembic import op

revision = "0010_certified_history"
down_revision = "0009_task_progress_key"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Only the historical identity of a submission is modeled here. Pending,
    # withdrawal and decision state belong to the future submission workflow.
    op.execute("""
        CREATE TABLE version_submission (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            version_id uuid NOT NULL,
            revision_number integer NOT NULL,
            submitted_by uuid NOT NULL REFERENCES account(id) ON DELETE RESTRICT,
            submitted_at timestamptz NOT NULL DEFAULT current_timestamp,
            CONSTRAINT version_submission_identity UNIQUE (version_id, id),
            CONSTRAINT submission_saved_revision FOREIGN KEY (version_id, revision_number)
                REFERENCES version_revision(version_id, number) ON DELETE RESTRICT
        )
    """)
    op.execute("""
        CREATE TABLE version_certification (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            version_id uuid NOT NULL,
            submission_id uuid NOT NULL,
            certified_by uuid NOT NULL REFERENCES account(id) ON DELETE RESTRICT,
            certified_at timestamptz NOT NULL DEFAULT current_timestamp,
            certified_context jsonb NOT NULL,
            CONSTRAINT version_certification_identity UNIQUE (version_id, id),
            CONSTRAINT one_certificate_per_submission UNIQUE (version_id, submission_id),
            CONSTRAINT certification_saved_submission FOREIGN KEY (version_id, submission_id)
                REFERENCES version_submission(version_id, id) ON DELETE RESTRICT,
            CONSTRAINT certification_has_context CHECK (
                jsonb_typeof(certified_context) = 'object'
                AND certified_context ?& ARRAY['name', 'item', 'chile_core_group',
                    'core_group_composition', 'periodicity', 'summary']
            )
        )
    """)
    op.execute("""
        ALTER TABLE resolution_version ADD COLUMN current_certification_id uuid,
            ADD CONSTRAINT version_current_certificate
                FOREIGN KEY (id, current_certification_id)
                REFERENCES version_certification(version_id, id) ON DELETE RESTRICT
    """)
    op.execute("""
        CREATE FUNCTION reject_certified_history_change() RETURNS trigger
        LANGUAGE plpgsql AS $$
        BEGIN
            RAISE EXCEPTION 'saved submission and certification history is immutable'
                USING ERRCODE = 'integrity_constraint_violation';
        END
        $$
    """)
    for table in ("version_submission", "version_certification"):
        op.execute(f"""
            CREATE TRIGGER {table}_immutable BEFORE UPDATE OR DELETE ON {table}
            FOR EACH ROW EXECUTE FUNCTION reject_certified_history_change()
        """)


def downgrade() -> None:
    # Match dependency order and exclude concurrent inserts during the emptiness check.
    op.execute(
        "LOCK TABLE resolution_version, version_submission, version_certification"
    )
    op.execute("""
        DO $$
        BEGIN
            IF EXISTS (SELECT 1 FROM version_submission)
                OR EXISTS (SELECT 1 FROM version_certification) THEN
                RAISE EXCEPTION 'cannot downgrade with saved submission or certification history'
                    USING ERRCODE = 'integrity_constraint_violation';
            END IF;
        END
        $$
    """)
    op.execute("ALTER TABLE resolution_version DROP COLUMN current_certification_id")
    op.drop_table("version_certification")
    op.drop_table("version_submission")
    op.execute("DROP FUNCTION reject_certified_history_change()")
