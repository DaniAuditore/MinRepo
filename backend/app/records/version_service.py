from uuid import UUID

from sqlalchemy import Connection

from app.core.audit import AuditEntry, write_audit
from app.core.errors import Conflict, Forbidden, NotFound, ValidationFailed
from app.core.sql_actor import load_active_actor
from app.records import version_store as store
from app.records.domain import visible_sensitivities
from app.records.version_content import merge_content
from app.records.version_store import Tag, WorkRevision


_VERSION_NOT_FOUND_MESSAGE = "La versión no existe"


def _editable_version(
    db: Connection, actor_id: UUID, version_id: UUID, *, write: bool = False
):
    actor = load_active_actor(db, actor_id)
    version = store.load_version(db, version_id, write=write)
    if actor is None or version is None:
        raise NotFound(_VERSION_NOT_FOUND_MESSAGE)
    levels = (
        ("baja",) if actor.role == "Pregrado" else visible_sensitivities(actor.role)
    )
    if version.sensitivity not in levels:
        raise NotFound(_VERSION_NOT_FOUND_MESSAGE)
    if not store.has_edit_assignment(db, version_id, actor_id):
        if actor.role == "Pregrado":
            raise NotFound(_VERSION_NOT_FOUND_MESSAGE)
        raise Forbidden("Se requiere una tarea activa asignada a esta versión")
    if (
        version.locked
        or version.lifecycle != "Activa"
        or version.work_state != "Editable"
    ):
        raise Conflict("La versión no está disponible para editar")
    return version


def open_work(db: Connection, actor_id: UUID, version_id: UUID) -> WorkRevision:
    _editable_version(db, actor_id, version_id)
    return store.latest_work(db, version_id)


def save_work(
    db: Connection, actor_id: UUID, version_id: UUID, expected: int, changes: dict
) -> WorkRevision:
    version = _editable_version(db, actor_id, version_id, write=True)
    latest = store.latest_work(db, version_id)
    if latest.number != expected:
        raise Conflict(
            "Otro usuario guardó una revisión. Recargue antes de volver a editar"
        )

    changes = changes.copy()
    if "tag_ids" in changes:
        ids = set(changes.pop("tag_ids") or [])
        tags = store.list_tags(db, sorted(ids)) if ids else []
        if len(tags) != len(ids):
            raise ValidationFailed(
                {"tag_ids": "Seleccione etiquetas del catálogo vigente"}
            )
        changes["tags"] = [{"id": str(tag.id), "name": tag.name} for tag in tags]
    content = merge_content(latest.content, changes)
    if content == latest.content:
        return latest
    updated = store.append_revision(db, version_id, expected + 1, actor_id, content)
    fields = {
        field: {"before": latest.content.get(field), "after": content.get(field)}
        for field in sorted(content.keys() | latest.content.keys())
        if latest.content.get(field) != content.get(field)
    }
    write_audit(
        db,
        actor_id,
        AuditEntry(
            "resolution_version.edited",
            "resolution_version",
            version_id,
            changes={
                "resolution_id": str(version.resolution_id),
                "previous_revision": expected,
                "revision": updated.number,
                "fields": fields,
            },
        ),
    )
    return updated


def create_tag(db: Connection, actor_id: UUID, name: str) -> Tag:
    actor = load_active_actor(db, actor_id)
    if actor is None or actor.role != "Dirección":
        raise Forbidden("Solo Dirección mantiene el catálogo")
    tag = store.insert_tag(db, name, actor_id)
    if tag is None:
        raise Conflict("Ya existe una etiqueta con ese nombre")
    write_audit(
        db,
        actor_id,
        AuditEntry("tag.create", "thematic_tag", tag.id, changes={"name": tag.name}),
    )
    return tag
