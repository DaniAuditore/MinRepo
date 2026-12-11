"""F05: CU-08 editing of an assigned version (SRS RF-08 p. 13, D.8 pp. 93-94).

- a saved revision may carry the operation key of its save (CU-08 F3);
  revision 1, created with the version, has none;
- revisions and their tags are append-only (RF-08.2, RF-08.6): a trigger
  rejects UPDATE and DELETE;
- the tag catalog has case-insensitive unique names (RF-08.4);
- each revision holds 0..* catalog tags (D.8 Revision-Tag).
"""

from alembic import op

revision = "0007_version_editing"
down_revision = "0006_tasks"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("ALTER TABLE version_revision ADD COLUMN operation_key uuid UNIQUE")
    op.execute("""
        CREATE TABLE tag (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            name text NOT NULL
                CHECK (btrim(name) <> '' AND name = btrim(name) AND length(name) <= 80),
            created_by uuid NOT NULL REFERENCES account(id) ON DELETE RESTRICT,
            created_at timestamptz NOT NULL DEFAULT current_timestamp
        )
    """)
    op.execute("CREATE UNIQUE INDEX tag_name_unique ON tag (lower(name))")
    op.execute("""
        CREATE TABLE version_revision_tag (
            version_id uuid NOT NULL,
            number integer NOT NULL,
            tag_id uuid NOT NULL REFERENCES tag(id) ON DELETE RESTRICT,
            PRIMARY KEY (version_id, number, tag_id),
            CONSTRAINT revision_tag_revision FOREIGN KEY (version_id, number)
                REFERENCES version_revision(version_id, number) ON DELETE RESTRICT
        )
    """)
    op.execute("CREATE INDEX version_revision_tag_tag ON version_revision_tag(tag_id)")
    op.execute("""
        CREATE FUNCTION reject_revision_change() RETURNS trigger
        LANGUAGE plpgsql AS $$
        BEGIN
            RAISE EXCEPTION 'saved revisions are immutable'
                USING ERRCODE = 'integrity_constraint_violation';
        END
        $$
    """)
    for table in ("version_revision", "version_revision_tag"):
        op.execute(
            f"CREATE TRIGGER {table}_immutable BEFORE UPDATE OR DELETE ON {table} "
            "FOR EACH ROW EXECUTE FUNCTION reject_revision_change()"
        )


def downgrade() -> None:
    for table in ("version_revision", "version_revision_tag"):
        op.execute(f"DROP TRIGGER {table}_immutable ON {table}")
    op.execute("DROP FUNCTION reject_revision_change()")
    op.drop_table("version_revision_tag")
    op.drop_table("tag")
    op.execute("ALTER TABLE version_revision DROP COLUMN operation_key")
