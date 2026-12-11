"""PostgreSQL store for F05 (CU-08).

Lock order (extends ADR 007 and the F04 order): accounts (FOR SHARE, via the
actor lookup), then the resolution (FOR SHARE) with the version row
(FOR UPDATE), then the editor's task (FOR SHARE). Holding the version row
serializes saves of one version, so the expected revision is compared with
the committed latest one (CT-01). The task lock waits for a concurrent close,
review or suspension and re-reads its status, so a task that stops being
active never enables a save.
"""

from typing import Any
from uuid import UUID

from sqlalchemy import Connection, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.sql import bindparam

from app.core.actor import Actor
from app.core.audit import AuditEntry, write_audit
from app.core.errors import Conflict
from app.core.sql_actor import load_active_actor
from app.versions.domain import Revision, RevisionDraft, Tag, WorkVersion

_VERSION = """
    SELECT v.id, v.resolution_id, r.name AS resolution_name, r.item, r.sensitivity,
           (r.locked OR r.lifecycle = 'Inactiva') AS blocked, v.year,
           s.kind || ' ' || lpad(s.number::text, 2, '0') || '/' || s.year
               AS session_label,
           v.work_state
    FROM resolution_version v
    JOIN resolution r ON r.id = v.resolution_id
    JOIN cdh_session s ON s.id = v.session_id
    WHERE v.id = :id
"""

_INSERT_REVISION = text(
    "INSERT INTO version_revision "
    "(version_id, number, content, author_id, operation_key) "
    "VALUES (:version, :number, :content, :author, :key)"
).bindparams(bindparam("content", type_=JSONB))


class SqlVersionsStore:
    def __init__(self, connection: Connection) -> None:
        self.connection = connection

    def load_active_actor(self, account_id: UUID) -> Actor | None:
        return load_active_actor(self.connection, account_id)

    def record(self, actor_id: UUID, entry: AuditEntry) -> None:
        write_audit(self.connection, actor_id, entry)

    def work_version(self, version_id: UUID, lock: bool = False) -> WorkVersion | None:
        sql = _VERSION + (" FOR UPDATE OF v FOR SHARE OF r" if lock else "")
        row = self.connection.execute(text(sql), {"id": version_id}).one_or_none()
        return None if row is None else WorkVersion(**row._asdict())

    def has_task(self, version_id: UUID, account_id: UUID, active_only: bool) -> bool:
        statuses = (
            "('En curso')" if active_only else "('En curso', 'Pendiente de revisión')"
        )
        rows = self.connection.execute(
            text(
                "SELECT id FROM task WHERE object_type = 'version' "
                "AND version_id = :version AND assignee_id = :account "
                f"AND status IN {statuses} FOR SHARE"
            ),
            {"version": version_id, "account": account_id},
        ).all()
        return bool(rows)

    def revisions(self, version_id: UUID) -> list[Revision]:
        tags: dict[int, list[Tag]] = {}
        for row in self.connection.execute(
            text(
                "SELECT rt.number, t.id, t.name FROM version_revision_tag rt "
                "JOIN tag t ON t.id = rt.tag_id WHERE rt.version_id = :id "
                "ORDER BY lower(t.name)"
            ),
            {"id": version_id},
        ):
            tags.setdefault(row.number, []).append(Tag(row.id, row.name))
        rows = self.connection.execute(
            text(
                "SELECT vr.number, vr.content, vr.author_id, "
                "a.identifier AS author_identifier, vr.created_at "
                "FROM version_revision vr JOIN account a ON a.id = vr.author_id "
                "WHERE vr.version_id = :id ORDER BY vr.number"
            ),
            {"id": version_id},
        )
        return [
            Revision(
                number=row.number,
                content=dict(row.content),
                tags=tuple(tags.get(row.number, ())),
                author_id=row.author_id,
                author_identifier=row.author_identifier,
                created_at=row.created_at,
            )
            for row in rows
        ]

    def revision_by_key(self, operation_key: UUID) -> tuple[UUID, UUID] | None:
        row = self.connection.execute(
            text(
                "SELECT version_id, author_id FROM version_revision "
                "WHERE operation_key = :key"
            ),
            {"key": operation_key},
        ).one_or_none()
        return None if row is None else (row.version_id, row.author_id)

    def insert_revision(self, draft: RevisionDraft, author_id: UUID) -> None:
        values: dict[str, Any] = {
            "version": draft.version_id,
            "number": draft.number,
            "content": draft.content,
            "author": author_id,
            "key": draft.operation_key,
        }
        self.connection.execute(_INSERT_REVISION, values)
        for tag_id in draft.tag_ids:
            self.connection.execute(
                text(
                    "INSERT INTO version_revision_tag (version_id, number, tag_id) "
                    "VALUES (:version, :number, :tag)"
                ),
                {"version": draft.version_id, "number": draft.number, "tag": tag_id},
            )

    def tags(self) -> list[Tag]:
        rows = self.connection.execute(
            text("SELECT id, name FROM tag ORDER BY lower(name)")
        )
        return [Tag(row.id, row.name) for row in rows]

    def tag_named(self, name: str) -> Tag | None:
        row = self.connection.execute(
            text("SELECT id, name FROM tag WHERE lower(name) = lower(:name)"),
            {"name": name},
        ).one_or_none()
        return None if row is None else Tag(row.id, row.name)

    def insert_tag(self, name: str, author_id: UUID) -> Tag:
        # A concurrent creation of the same name loses here instead of failing.
        row = self.connection.execute(
            text(
                "INSERT INTO tag (name, created_by) VALUES (:name, :author) "
                "ON CONFLICT ((lower(name))) DO NOTHING RETURNING id, name"
            ),
            {"name": name, "author": author_id},
        ).one_or_none()
        if row is None:
            raise Conflict("La etiqueta ya existe en el catálogo")
        return Tag(row.id, row.name)
