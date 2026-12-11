"""Identify local bootstrap without inventing an authenticated actor."""

from alembic import op

revision = "0003_identity_bootstrap"
down_revision = "0002_identity"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("ALTER TABLE audit_event ALTER COLUMN actor_id DROP NOT NULL")
    op.execute("""
        ALTER TABLE audit_event ADD CONSTRAINT audit_event_actor_provenance CHECK (
            (actor_id IS NOT NULL AND action <> 'account.bootstrap')
            OR (actor_id IS NULL AND action = 'account.bootstrap'
                AND object_type = 'account' AND changes = '{"source":"local_cli"}'::jsonb)
        )
    """)


def downgrade() -> None:
    # A populated deployment cannot represent this event in the older schema.
    op.execute("ALTER TABLE audit_event ALTER COLUMN actor_id SET NOT NULL")
    op.execute("ALTER TABLE audit_event DROP CONSTRAINT audit_event_actor_provenance")
