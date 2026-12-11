"""CDH sessions catalogue (RF-16; dictionary 3.2.26). Provisional id: F02.

Not authentication sessions. ``UNIQUE (id, year)`` lets period versions
reference (session, year) so a version's year always matches its session.
"""

from alembic import op

revision = "0003_cdh_sessions"
down_revision = "0002_identity"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""
        CREATE TABLE cdh_session (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            kind text NOT NULL CHECK (kind IN ('Ordinaria', 'Extraordinaria')),
            number integer NOT NULL CHECK (number > 0),
            year integer NOT NULL CHECK (year BETWEEN 1900 AND 2100),
            topic text CHECK (topic IS NULL OR (topic <> '' AND topic = btrim(topic))),
            date_status text NOT NULL
                CHECK (date_status IN ('Confirmadas', 'Tentativas', 'Por confirmar')),
            starts_on date,
            ends_on date,
            revision integer NOT NULL DEFAULT 1 CHECK (revision > 0),
            created_by uuid NOT NULL REFERENCES account(id) ON DELETE RESTRICT,
            created_at timestamptz NOT NULL DEFAULT current_timestamp,
            updated_at timestamptz NOT NULL DEFAULT current_timestamp,
            CONSTRAINT cdh_session_key UNIQUE (kind, number, year),
            CONSTRAINT cdh_session_id_year UNIQUE (id, year),
            CONSTRAINT cdh_session_topic_required
                CHECK (kind <> 'Extraordinaria' OR topic IS NOT NULL),
            CONSTRAINT cdh_session_dates_match_status CHECK (
                CASE WHEN date_status = 'Por confirmar'
                     THEN starts_on IS NULL AND ends_on IS NULL
                     ELSE starts_on IS NOT NULL AND ends_on IS NOT NULL END
            ),
            CONSTRAINT cdh_session_range CHECK (ends_on >= starts_on)
        )
    """)
    op.execute("CREATE INDEX cdh_session_year ON cdh_session(year, starts_on)")


def downgrade() -> None:
    op.drop_table("cdh_session")
