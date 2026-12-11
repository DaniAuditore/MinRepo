"""Create durable account identities, revocable sessions, and business events."""

from alembic import op

revision = "0002_identity"
down_revision = "0001_baseline"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""
        CREATE TABLE account (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            identifier varchar(128) UNIQUE NOT NULL
                CHECK (identifier <> '' AND identifier = btrim(identifier)),
            role text NOT NULL CHECK (role IN ('Dirección', 'Funcionario', 'ACADE', 'Pregrado')),
            active boolean NOT NULL DEFAULT true,
            password_hash text NOT NULL,
            created_at timestamptz NOT NULL DEFAULT current_timestamp
        )
    """)
    op.execute("""
        CREATE TABLE auth_session (
            digest bytea PRIMARY KEY CHECK (octet_length(digest) = 32),
            account_id uuid NOT NULL REFERENCES account(id) ON DELETE RESTRICT,
            issued_at timestamptz NOT NULL,
            expires_at timestamptz NOT NULL CHECK (expires_at > issued_at),
            revoked_at timestamptz
        )
    """)
    op.execute("CREATE INDEX auth_session_account ON auth_session(account_id)")
    op.execute("""
        CREATE TABLE audit_event (
            id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            occurred_at timestamptz NOT NULL DEFAULT current_timestamp,
            actor_id uuid NOT NULL REFERENCES account(id) ON DELETE RESTRICT,
            action text NOT NULL CHECK (action <> ''),
            object_type text NOT NULL CHECK (object_type <> ''),
            object_id uuid NOT NULL,
            reason text,
            changes jsonb NOT NULL DEFAULT '{}' CHECK (jsonb_typeof(changes) = 'object')
        )
    """)
    op.execute("CREATE INDEX audit_actor_time ON audit_event(actor_id, occurred_at)")
    op.execute(
        "CREATE INDEX audit_object_time ON audit_event(object_type, object_id, occurred_at)"
    )
    op.execute("CREATE INDEX audit_time ON audit_event(occurred_at)")


def downgrade() -> None:
    op.drop_table("audit_event")
    op.drop_table("auth_session")
    op.drop_table("account")
