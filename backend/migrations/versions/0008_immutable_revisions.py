"""Prevent overwrites and deletion of saved content and tag snapshots."""

from alembic import op

revision = "0008_immutable_revisions"
down_revision = "0007_tags"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""
        CREATE FUNCTION reject_revision_change() RETURNS trigger
        LANGUAGE plpgsql AS $$
        BEGIN
            RAISE EXCEPTION 'saved revisions are immutable'
                USING ERRCODE = 'integrity_constraint_violation';
        END
        $$
    """)
    op.execute("""
        CREATE TRIGGER version_revision_immutable
        BEFORE UPDATE OR DELETE ON version_revision
        FOR EACH ROW EXECUTE FUNCTION reject_revision_change()
    """)


def downgrade() -> None:
    op.execute("DROP TRIGGER version_revision_immutable ON version_revision")
    op.execute("DROP FUNCTION reject_revision_change()")
