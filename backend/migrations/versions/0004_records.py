"""Classification requests, resolutions and period versions (F03). Provisional id.

RF-04..07; dictionary 3.2.26; D.3/D.8 integrity:
- a request has at most one resolution (unique ``resolution.request_id``);
- a resolution comes from one request *or* a direct creation key, never both;
- one version per resolution/year/session (RN-02), year bound to its session;
- each version starts with content revision 1 (D.8 Version 1..* Revision);
- every decision belongs to one submitted request revision; return/reject
  require an observation, approval requires sensitivity, year and session.
"""

from alembic import op

revision = "0004_records"
down_revision = "0003_cdh_sessions"
branch_labels = None
depends_on = None

_NONBLANK = "{0} <> '' AND {0} = btrim({0})"
_ITEMS = "'I','II','III','IV','V','VI','VII','VIII','IX','X'"


def upgrade() -> None:
    op.execute(f"""
        CREATE TABLE classification_request (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            operation_key uuid NOT NULL UNIQUE,
            author_id uuid NOT NULL REFERENCES account(id) ON DELETE RESTRICT,
            name text NOT NULL CHECK ({_NONBLANK.format("name")}),
            item text NOT NULL CHECK (item IN ({_ITEMS})),
            context text NOT NULL CHECK ({_NONBLANK.format("context")}),
            reference text NOT NULL CHECK ({_NONBLANK.format("reference")}),
            year integer CHECK (year BETWEEN 1900 AND 2100),
            session_id uuid,
            status text NOT NULL DEFAULT 'Pendiente'
                CHECK (status IN ('Pendiente', 'Devuelta', 'Rechazada', 'Aprobada')),
            revision integer NOT NULL DEFAULT 1 CHECK (revision > 0),
            created_at timestamptz NOT NULL DEFAULT current_timestamp,
            updated_at timestamptz NOT NULL DEFAULT current_timestamp,
            CONSTRAINT request_session_has_year
                CHECK (session_id IS NULL OR year IS NOT NULL),
            CONSTRAINT request_session FOREIGN KEY (session_id, year)
                REFERENCES cdh_session(id, year) ON UPDATE RESTRICT ON DELETE RESTRICT
        )
    """)
    op.execute(
        "CREATE INDEX classification_request_author "
        "ON classification_request(author_id, created_at)"
    )
    op.execute(f"""
        CREATE TABLE classification_request_revision (
            request_id uuid NOT NULL
                REFERENCES classification_request(id) ON DELETE RESTRICT,
            revision integer NOT NULL CHECK (revision > 0),
            name text NOT NULL CHECK ({_NONBLANK.format("name")}),
            item text NOT NULL CHECK (item IN ({_ITEMS})),
            context text NOT NULL CHECK ({_NONBLANK.format("context")}),
            reference text NOT NULL CHECK ({_NONBLANK.format("reference")}),
            year integer,
            session_id uuid,
            submitted_by uuid NOT NULL REFERENCES account(id) ON DELETE RESTRICT,
            submitted_at timestamptz NOT NULL DEFAULT current_timestamp,
            PRIMARY KEY (request_id, revision)
        )
    """)
    op.execute("""
        CREATE TABLE classification_decision (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            request_id uuid NOT NULL,
            request_revision integer NOT NULL,
            decision text NOT NULL
                CHECK (decision IN ('Aprobada', 'Devuelta', 'Rechazada')),
            observation text,
            sensitivity text CHECK (sensitivity IN ('baja', 'media', 'alta')),
            year integer,
            session_id uuid,
            decided_by uuid NOT NULL REFERENCES account(id) ON DELETE RESTRICT,
            decided_at timestamptz NOT NULL DEFAULT current_timestamp,
            CONSTRAINT decision_of_revision FOREIGN KEY (request_id, request_revision)
                REFERENCES classification_request_revision(request_id, revision)
                ON DELETE RESTRICT,
            CONSTRAINT one_decision_per_revision UNIQUE (request_id, request_revision),
            CONSTRAINT decision_reason CHECK (
                decision = 'Aprobada'
                OR (observation IS NOT NULL AND btrim(observation) <> '')
            ),
            CONSTRAINT approval_classification CHECK (
                decision <> 'Aprobada'
                OR (sensitivity IS NOT NULL AND year IS NOT NULL
                    AND session_id IS NOT NULL)
            ),
            CONSTRAINT decision_session FOREIGN KEY (session_id, year)
                REFERENCES cdh_session(id, year) ON UPDATE RESTRICT ON DELETE RESTRICT
        )
    """)
    op.execute(f"""
        CREATE TABLE resolution (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            request_id uuid UNIQUE
                REFERENCES classification_request(id) ON DELETE RESTRICT,
            operation_key uuid UNIQUE,
            name text NOT NULL CHECK ({_NONBLANK.format("name")}),
            item text NOT NULL CHECK (item IN ({_ITEMS})),
            context text NOT NULL CHECK ({_NONBLANK.format("context")}),
            reference text NOT NULL CHECK ({_NONBLANK.format("reference")}),
            sensitivity text NOT NULL CHECK (sensitivity IN ('baja', 'media', 'alta')),
            lifecycle text NOT NULL DEFAULT 'Activa'
                CHECK (lifecycle IN ('Activa', 'Inactiva', 'Fusionada')),
            locked boolean NOT NULL DEFAULT false,
            created_by uuid NOT NULL REFERENCES account(id) ON DELETE RESTRICT,
            created_at timestamptz NOT NULL DEFAULT current_timestamp,
            CONSTRAINT resolution_single_origin
                CHECK ((request_id IS NULL) <> (operation_key IS NULL))
        )
    """)
    op.execute("""
        CREATE TABLE resolution_version (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            resolution_id uuid NOT NULL REFERENCES resolution(id) ON DELETE RESTRICT,
            year integer NOT NULL,
            session_id uuid NOT NULL,
            work_state text NOT NULL DEFAULT 'Editable' CHECK (
                work_state IN ('Editable', 'Pendiente de Validación', 'Certificada')
            ),
            created_by uuid NOT NULL REFERENCES account(id) ON DELETE RESTRICT,
            created_at timestamptz NOT NULL DEFAULT current_timestamp,
            CONSTRAINT resolution_version_period UNIQUE (resolution_id, year, session_id),
            CONSTRAINT version_session FOREIGN KEY (session_id, year)
                REFERENCES cdh_session(id, year) ON UPDATE RESTRICT ON DELETE RESTRICT
        )
    """)
    op.execute(
        "CREATE INDEX resolution_version_session ON resolution_version(session_id)"
    )
    op.execute("""
        CREATE TABLE version_revision (
            version_id uuid NOT NULL
                REFERENCES resolution_version(id) ON DELETE RESTRICT,
            number integer NOT NULL CHECK (number > 0),
            content jsonb NOT NULL DEFAULT '{}'
                CHECK (jsonb_typeof(content) = 'object'),
            author_id uuid NOT NULL REFERENCES account(id) ON DELETE RESTRICT,
            created_at timestamptz NOT NULL DEFAULT current_timestamp,
            PRIMARY KEY (version_id, number)
        )
    """)


def downgrade() -> None:
    for table in (
        "version_revision",
        "resolution_version",
        "resolution",
        "classification_decision",
        "classification_request_revision",
        "classification_request",
    ):
        op.drop_table(table)
