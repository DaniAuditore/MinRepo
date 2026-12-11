"""PostgreSQL store for CDH sessions; constraints are the last line of defence."""

from uuid import UUID

from sqlalchemy import Connection, Row, text
from sqlalchemy.exc import IntegrityError

from app.cdh_sessions.domain import CdhSession, SessionDraft, SessionKind
from app.core.actor import Actor
from app.core.audit import AuditEntry, write_audit
from app.core.errors import Conflict
from app.core.sql_actor import load_active_actor

_COLUMNS = "id, kind, number, year, topic, date_status, starts_on, ends_on, revision"
_DUPLICATE = "Ya existe una sesión con ese tipo, número y año"


def session_from_row(row: Row) -> CdhSession:
    return CdhSession(
        id=row.id,
        kind=row.kind,
        number=row.number,
        year=row.year,
        topic=row.topic,
        date_status=row.date_status,
        starts_on=row.starts_on,
        ends_on=row.ends_on,
        revision=row.revision,
    )


class SqlSessionStore:
    def __init__(self, connection: Connection) -> None:
        self.connection = connection

    def load_active_actor(self, account_id: UUID) -> Actor | None:
        return load_active_actor(self.connection, account_id)

    def key_taken(
        self, kind: SessionKind, number: int, year: int, exclude: UUID | None
    ) -> bool:
        return (
            self.connection.execute(
                text(
                    "SELECT 1 FROM cdh_session WHERE kind = :kind AND number = :number "
                    "AND year = :year AND id IS DISTINCT FROM :exclude"
                ),
                {"kind": kind, "number": number, "year": year, "exclude": exclude},
            ).first()
            is not None
        )

    def _write(self, statement: str, params: dict[str, object]) -> CdhSession:
        try:
            with self.connection.begin_nested():
                row = self.connection.execute(text(statement), params).one()
        except IntegrityError as error:
            if error.orig is not None and error.orig.sqlstate == "23505":
                raise Conflict(_DUPLICATE) from None
            if error.orig is not None and error.orig.sqlstate == "23503":
                raise Conflict(
                    "El año no puede cambiar: la sesión tiene versiones asociadas"
                ) from None
            raise
        return session_from_row(row)

    def insert_session(self, draft: SessionDraft, actor_id: UUID) -> CdhSession:
        return self._write(
            "INSERT INTO cdh_session (kind, number, year, topic, date_status, "
            "starts_on, ends_on, created_by) VALUES (:kind, :number, :year, :topic, "
            f":date_status, :starts_on, :ends_on, :actor) RETURNING {_COLUMNS}",
            {**vars(draft), "actor": actor_id},
        )

    def lock_session(self, session_id: UUID) -> CdhSession | None:
        row = self.connection.execute(
            text(f"SELECT {_COLUMNS} FROM cdh_session WHERE id = :id FOR UPDATE"),
            {"id": session_id},
        ).one_or_none()
        return None if row is None else session_from_row(row)

    def update_session(self, session_id: UUID, draft: SessionDraft) -> CdhSession:
        return self._write(
            "UPDATE cdh_session SET kind = :kind, number = :number, year = :year, "
            "topic = :topic, date_status = :date_status, starts_on = :starts_on, "
            "ends_on = :ends_on, revision = revision + 1, updated_at = now() "
            f"WHERE id = :id RETURNING {_COLUMNS}",
            {**vars(draft), "id": session_id},
        )

    def list_sessions(self, year: int) -> list[CdhSession]:
        rows = self.connection.execute(
            text(
                f"SELECT {_COLUMNS} FROM cdh_session WHERE year = :year "
                "ORDER BY starts_on NULLS LAST, kind DESC, number"
            ),
            {"year": year},
        )
        return [session_from_row(row) for row in rows]

    def record(self, actor_id: UUID, entry: AuditEntry) -> None:
        write_audit(self.connection, actor_id, entry)
