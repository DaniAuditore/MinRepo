"""Add the catalog used by draft revisions."""

from alembic import op

revision = "0007_tags"
down_revision = "0006_tasks"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""
        CREATE TABLE thematic_tag (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            name text NOT NULL CHECK (length(btrim(name)) BETWEEN 1 AND 120),
            created_by uuid NOT NULL REFERENCES account(id) ON DELETE RESTRICT
        )
    """)
    op.execute("CREATE UNIQUE INDEX thematic_tag_name ON thematic_tag (lower(name))")


def downgrade() -> None:
    op.drop_table("thematic_tag")
