"""F05 application operations (CU-08). The caller owns the transaction."""

from dataclasses import dataclass
from typing import Protocol
from uuid import UUID

from app.core.actor import Actor, ActorSource, require_actor
from app.core.audit import AuditEntry
from app.core.errors import Conflict, Forbidden, NotFound, ValidationFailed
from app.versions.domain import (
    Revision,
    RevisionDraft,
    SaveInput,
    Tag,
    VersionDetail,
    WorkVersion,
    can_manage_tags,
    can_read_version,
    changed_fields,
    edit_denial,
    validate_content,
    validate_tag_name,
)


class VersionsStore(ActorSource, Protocol):
    def record(self, actor_id: UUID, entry: AuditEntry) -> None: ...

    def work_version(self, version_id: UUID, lock: bool = False) -> WorkVersion | None:
        """With ``lock`` the version row is held FOR UPDATE until commit."""
        ...

    def has_task(self, version_id: UUID, account_id: UUID, active_only: bool) -> bool:
        """An open task (En curso or Pendiente de revisión) or, with
        ``active_only``, an En curso task of this account on this version."""
        ...

    def revisions(self, version_id: UUID) -> list[Revision]:
        """Every revision of the version, oldest first (1..*)."""
        ...

    def revision_by_key(self, operation_key: UUID) -> tuple[UUID, UUID] | None:
        """(version_id, author_id) of the revision saved with this key."""
        ...

    def insert_revision(self, draft: RevisionDraft, author_id: UUID) -> None: ...

    def tags(self) -> list[Tag]: ...

    def tag_named(self, name: str) -> Tag | None:
        """Case-insensitive lookup in the catalog."""
        ...

    def insert_tag(self, name: str, author_id: UUID) -> Tag: ...


@dataclass(frozen=True)
class Saved:
    detail: VersionDetail
    replayed: bool


_DENIALS = {
    "state": (Conflict, "La versión no está Editable; no admite guardado directo"),
    "blocked": (
        Conflict,
        "La resolución está inactiva o bloqueada; la ficha no se edita",
    ),
    "task": (
        Forbidden,
        "Se requiere una tarea activa sobre esta versión para editarla",
    ),
}


def _readable(
    store: VersionsStore, actor: Actor, version_id: UUID, lock: bool = False
) -> WorkVersion:
    """Unknown and unauthorized versions look the same (no access by id)."""
    version = store.work_version(version_id, lock=lock)
    if version is None or not can_read_version(
        actor.role,
        version.sensitivity,
        store.has_task(version_id, actor.id, active_only=False),
    ):
        raise NotFound("Versión no encontrada")
    return version


def _detail(store: VersionsStore, actor: Actor, version: WorkVersion) -> VersionDetail:
    history = tuple(store.revisions(version.id))
    active = store.has_task(version.id, actor.id, active_only=True)
    return VersionDetail(
        version=version,
        current=history[-1],
        history=history,
        editable_by_me=edit_denial(actor, version, active) is None,
    )


def version_detail(
    store: VersionsStore, account_id: UUID, version_id: UUID
) -> VersionDetail:
    """CU-08 step 1: open the version with its current revision and history."""
    actor = require_actor(store, account_id)
    return _detail(store, actor, _readable(store, actor, version_id))


def revision(
    store: VersionsStore, account_id: UUID, version_id: UUID, number: int
) -> Revision:
    """RF-08.2: earlier revisions stay traceable."""
    actor = require_actor(store, account_id)
    _readable(store, actor, version_id)
    found = next((r for r in store.revisions(version_id) if r.number == number), None)
    if found is None:
        raise NotFound("Revisión no encontrada")
    return found


def _tag_ids(store: VersionsStore, requested: tuple[UUID, ...]) -> tuple[UUID, ...]:
    catalog = {tag.id for tag in store.tags()}
    unique = tuple(dict.fromkeys(requested))
    if any(tag_id not in catalog for tag_id in unique):
        raise ValidationFailed({"tag_ids": "Solo se aplican etiquetas del catálogo"})
    return unique


def save_revision(
    store: VersionsStore, account_id: UUID, version_id: UUID, data: SaveInput
) -> Saved:
    """CU-08 steps 2-5, A1, A2, A4, F1-F3."""
    actor = require_actor(store, account_id)
    version = _readable(store, actor, version_id, lock=True)
    replay = store.revision_by_key(data.operation_key)
    if replay is not None:
        if replay != (version_id, actor.id):
            raise Conflict("La clave de operación ya se usó en otro guardado")
        return Saved(_detail(store, actor, version), replayed=True)
    denial = edit_denial(
        actor, version, store.has_task(version_id, actor.id, active_only=True)
    )
    if denial is not None:
        error, message = _DENIALS.get(denial, (NotFound, "Versión no encontrada"))
        raise error(message)
    history = store.revisions(version_id)
    current = history[-1]
    if data.expected_revision != current.number:
        raise Conflict(
            "La ficha cambió desde que se abrió (revisión "
            f"{current.number}); consulte la versión actual antes de guardar"
        )
    content = validate_content(data.content)
    tag_ids = _tag_ids(store, data.tag_ids)
    draft = RevisionDraft(
        version_id=version_id,
        number=current.number + 1,
        content=content,
        tag_ids=tag_ids,
        operation_key=data.operation_key,
    )
    store.insert_revision(draft, actor.id)
    names = {tag.id: tag.name for tag in store.tags()}
    store.record(
        actor.id,
        AuditEntry(
            action="version.revision_saved",
            object_type="version",
            object_id=version_id,
            changes={
                "revision": draft.number,
                "fields": changed_fields(current.content, content),
                "tags": sorted(names[tag_id] for tag_id in tag_ids),
            },
        ),
    )
    return Saved(_detail(store, actor, version), replayed=False)


def list_tags(store: VersionsStore, account_id: UUID) -> list[Tag]:
    require_actor(store, account_id)
    return store.tags()


def create_tag(store: VersionsStore, account_id: UUID, name: str | None) -> Tag:
    """CU-08 A3 and A5: Dirección maintains the catalog."""
    actor = require_actor(store, account_id)
    if not can_manage_tags(actor.role):
        raise Forbidden("Solo Dirección mantiene el catálogo de etiquetas")
    value = validate_tag_name(name)
    if store.tag_named(value) is not None:
        raise Conflict("La etiqueta ya existe en el catálogo")
    tag = store.insert_tag(value, actor.id)
    store.record(
        actor.id,
        AuditEntry(
            action="tag.created",
            object_type="tag",
            object_id=tag.id,
            changes={"name": tag.name},
        ),
    )
    return tag
