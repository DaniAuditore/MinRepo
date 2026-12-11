from datetime import datetime
from uuid import UUID

from sqlalchemy import Connection

from app.core.actor import Actor, Role
from app.core.errors import Forbidden, NotFound, ValidationFailed
from app.records import service as records
from app.records.repository import SqlRecordsStore
from app.tasks.service import visible_task
from app.traceability import repository
from app.traceability.repository import AuditFilter, EventPage, ObjectType


def require_auditor(role: Role) -> None:
    if role != "Dirección":
        raise Forbidden("La auditoría global corresponde a Dirección")


def validate_period(start: datetime | None, end: datetime | None) -> None:
    for name, value in (("from", start), ("to", end)):
        if value is not None and value.utcoffset() is None:
            raise ValidationFailed({name: "Indique fecha, hora y zona horaria"})
    if start is not None and end is not None and start > end:
        raise ValidationFailed({"to": "El fin no puede preceder al inicio"})


def global_audit(db: Connection, actor: Actor, filters: AuditFilter) -> EventPage:
    require_auditor(actor.role)
    validate_period(filters.start, filters.end)
    return repository.fetch_events(db, filters)


def _scope(
    db: Connection, actor: Actor, kind: ObjectType, object_id: UUID
) -> dict[str, list[UUID]]:
    if kind in {"resolution", "resolution_version"}:
        resolution_id = (
            object_id
            if kind == "resolution"
            else repository.resolution_for_version(db, object_id)
        )
        if resolution_id is None or not repository.lock_scope_object(
            db, "resolution", resolution_id
        ):
            raise NotFound()
        if actor.role == "Pregrado":
            repository.lock_assignments(db, resolution_id, actor.id)
        try:
            resolution = records.resolution_detail(
                SqlRecordsStore(db), actor.id, resolution_id
            )
        except NotFound:
            raise NotFound() from None
        versions = [version.id for version in resolution.versions]
        if kind == "resolution":
            return {kind: [object_id], "resolution_version": versions}
        if object_id not in versions:
            raise NotFound()
    elif kind == "task":
        visible_task(db, actor, object_id, lock=True)
    elif kind == "classification_request":
        records.request_detail(SqlRecordsStore(db), actor.id, object_id)
    elif (
        kind in {"account", "thematic_tag"} and actor.role != "Dirección"
    ) or not repository.lock_scope_object(db, kind, object_id):
        raise NotFound()
    return {kind: [object_id]}


def object_history(
    db: Connection,
    actor: Actor,
    kind: ObjectType,
    object_id: UUID,
    filters: AuditFilter,
) -> EventPage:
    return repository.fetch_events(db, filters, _scope(db, actor, kind, object_id))
