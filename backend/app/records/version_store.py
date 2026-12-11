from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from sqlalchemy import Connection, bindparam, text
from sqlalchemy.dialects.postgresql import JSONB


@dataclass(frozen=True)
class WorkRevision:
    version_id: UUID
    number: int
    content: dict[str, object]
    author_id: UUID
    created_at: datetime


@dataclass(frozen=True)
class Tag:
    id: UUID
    name: str


_REVISION = "version_id, number, content, author_id, created_at"


def load_version(db: Connection, version_id: UUID, *, write: bool = False):
    mode = "UPDATE" if write else "SHARE"
    return db.execute(
        text(f"""SELECT v.id, r.id AS resolution_id, v.work_state, r.sensitivity, r.lifecycle, r.locked
            FROM resolution_version v JOIN resolution r ON r.id = v.resolution_id
            WHERE v.id = :id FOR {mode} OF v FOR SHARE OF r"""),
        {"id": version_id},
    ).one_or_none()


def has_edit_assignment(db: Connection, version_id: UUID, actor_id: UUID) -> bool:
    return (
        db.execute(
            text("""SELECT id FROM task WHERE version_id = :version AND assignee_id = :actor
            AND state = 'En curso' ORDER BY id LIMIT 1 FOR SHARE"""),
            {"version": version_id, "actor": actor_id},
        ).first()
        is not None
    )


def latest_work(db: Connection, version_id: UUID) -> WorkRevision:
    row = (
        db.execute(
            text(
                f"SELECT {_REVISION} FROM version_revision WHERE version_id = :id ORDER BY number DESC LIMIT 1"
            ),
            {"id": version_id},
        )
        .mappings()
        .one()
    )
    return WorkRevision(**row)


def append_revision(
    db: Connection, version: UUID, number: int, actor: UUID, content: dict
) -> WorkRevision:
    statement = text(f"""INSERT INTO version_revision (version_id, number, author_id, content)
        VALUES (:version, :number, :actor, :content) RETURNING {_REVISION}""").bindparams(
        bindparam("content", type_=JSONB)
    )
    row = (
        db.execute(
            statement,
            {"version": version, "number": number, "actor": actor, "content": content},
        )
        .mappings()
        .one()
    )
    return WorkRevision(**row)


def list_tags(db: Connection, ids: list[UUID] | None = None) -> list[Tag]:
    condition = "WHERE id = ANY(:ids)" if ids is not None else ""
    rows = db.execute(
        text(f"SELECT id, name FROM thematic_tag {condition} ORDER BY lower(name), id"),
        {"ids": ids} if ids is not None else {},
    ).mappings()
    return [Tag(**row) for row in rows]


def insert_tag(db: Connection, name: str, actor: UUID) -> Tag | None:
    row = (
        db.execute(
            text("""INSERT INTO thematic_tag (name, created_by) VALUES (:name, :actor)
            ON CONFLICT DO NOTHING RETURNING id, name"""),
            {"name": name, "actor": actor},
        )
        .mappings()
        .one_or_none()
    )
    return Tag(**row) if row is not None else None
