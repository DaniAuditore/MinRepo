from dataclasses import dataclass
from datetime import datetime
from typing import Literal
from uuid import UUID

from sqlalchemy import Connection, text

from app.traceability.projection import public_changes

ObjectType = Literal[
    "account",
    "cdh_session",
    "classification_request",
    "resolution",
    "resolution_version",
    "task",
    "thematic_tag",
]
_SIMPLE_TABLES = {"account", "cdh_session", "thematic_tag", "resolution"}


@dataclass(frozen=True)
class AuditFilter:
    actor_id: UUID | None = None
    object_type: ObjectType | None = None
    object_id: UUID | None = None
    start: datetime | None = None
    end: datetime | None = None
    before: int | None = None
    limit: int = 50


@dataclass(frozen=True)
class Event:
    id: int
    actor_id: UUID | None
    actor: str | None
    occurred_at: datetime
    action: str
    object_type: str
    object_id: UUID
    reason: str | None
    changes: dict[str, object]


@dataclass(frozen=True)
class EventPage:
    events: list[Event]
    next_before: int | None


def fetch_events(
    db: Connection, filters: AuditFilter, scope: dict[str, list[UUID]] | None = None
) -> EventPage:
    params: dict[str, object] = {"limit": filters.limit + 1}
    conditions = []
    for name, value, expression in (
        ("actor", filters.actor_id, "e.actor_id = :actor"),
        ("type", filters.object_type, "e.object_type = :type"),
        ("object", filters.object_id, "e.object_id = :object"),
        ("start", filters.start, "e.occurred_at >= :start"),
        ("end", filters.end, "e.occurred_at <= :end"),
        ("before", filters.before, "e.id < :before"),
    ):
        if value is not None:
            conditions.append(expression)
            params[name] = value
    if scope:
        allowed = []
        for index, (kind, ids) in enumerate(scope.items()):
            allowed.append(
                f"(e.object_type = :kind{index} AND e.object_id = ANY(:ids{index}))"
            )
            params.update({f"kind{index}": kind, f"ids{index}": ids})
        conditions.append(f"({' OR '.join(allowed)})")
    where = " AND ".join(conditions) or "TRUE"
    rows = (
        db.execute(
            text(f"""SELECT e.id, e.actor_id, a.identifier AS actor, e.occurred_at, e.action,
            e.object_type, e.object_id, e.reason, e.changes
            FROM audit_event e LEFT JOIN account a ON a.id = e.actor_id
            WHERE {where} ORDER BY e.id DESC LIMIT :limit"""),
            params,
        )
        .mappings()
        .all()
    )
    events = [
        Event(**{**row, "changes": public_changes(row["action"], row["changes"])})
        for row in rows[: filters.limit]
    ]
    return EventPage(events, events[-1].id if len(rows) > filters.limit else None)


def lock_scope_object(db: Connection, kind: str, object_id: UUID) -> bool:
    if kind not in _SIMPLE_TABLES:
        raise ValueError("Unsupported simple audit object")
    return (
        db.execute(
            text(f"SELECT id FROM {kind} WHERE id = :id FOR SHARE"), {"id": object_id}
        ).first()
        is not None
    )


def resolution_for_version(db: Connection, version_id: UUID) -> UUID | None:
    return db.execute(
        text("SELECT resolution_id FROM resolution_version WHERE id = :id"),
        {"id": version_id},
    ).scalar_one_or_none()


def lock_assignments(db: Connection, resolution_id: UUID, actor_id: UUID) -> None:
    db.execute(
        text("""SELECT t.id FROM task t LEFT JOIN resolution_version v ON v.id = t.version_id
            WHERE t.assignee_id = :actor AND t.state IN ('En curso', 'Pendiente de revisión')
            AND (t.resolution_id = :resolution OR v.resolution_id = :resolution)
            ORDER BY t.id FOR SHARE OF t"""),
        {"actor": actor_id, "resolution": resolution_id},
    ).all()
