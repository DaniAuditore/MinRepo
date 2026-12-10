"""CU-16 application operations. The caller owns the transaction."""

from typing import Protocol
from uuid import UUID

from app.cdh_sessions.domain import (
    CdhSession,
    SessionDraft,
    SessionInput,
    SessionKind,
    can_manage_sessions,
    validate_session,
)
from app.core.actor import Actor, ActorSource, require_actor
from app.core.audit import AuditEntry
from app.core.errors import Conflict, Forbidden, NotFound


class SessionStore(ActorSource, Protocol):
    def key_taken(
        self, kind: SessionKind, number: int, year: int, exclude: UUID | None
    ) -> bool: ...

    def insert_session(self, draft: SessionDraft, actor_id: UUID) -> CdhSession: ...

    def lock_session(self, session_id: UUID) -> CdhSession | None: ...

    def update_session(self, session_id: UUID, draft: SessionDraft) -> CdhSession: ...

    def list_sessions(self, year: int) -> list[CdhSession]: ...

    def record(self, actor_id: UUID, entry: AuditEntry) -> None: ...


def _manager(store: SessionStore, account_id: UUID) -> Actor:
    actor = require_actor(store, account_id)
    if not can_manage_sessions(actor.role):
        raise Forbidden("Solo Dirección y funcionarios gestionan sesiones")
    return actor


def _changes(session: CdhSession) -> dict[str, object]:
    return {
        "kind": session.kind,
        "number": session.number,
        "year": session.year,
        "topic": session.topic,
        "date_status": session.date_status,
        "starts_on": session.starts_on and session.starts_on.isoformat(),
        "ends_on": session.ends_on and session.ends_on.isoformat(),
        "revision": session.revision,
    }


_DUPLICATE = "Ya existe una sesión con ese tipo, número y año"


def register_session(
    store: SessionStore, account_id: UUID, data: SessionInput
) -> CdhSession:
    actor = _manager(store, account_id)
    draft = validate_session(data)
    if store.key_taken(draft.kind, draft.number, draft.year, exclude=None):
        raise Conflict(_DUPLICATE)
    session = store.insert_session(draft, actor.id)
    store.record(
        actor.id,
        AuditEntry(
            "cdh_session.created", "cdh_session", session.id, None, _changes(session)
        ),
    )
    return session


def update_session(
    store: SessionStore,
    account_id: UUID,
    session_id: UUID,
    expected_revision: int,
    data: SessionInput,
) -> CdhSession:
    actor = _manager(store, account_id)
    current = store.lock_session(session_id)
    if current is None:
        raise NotFound("La sesión no existe")
    if current.revision != expected_revision:
        raise Conflict("La sesión cambió desde que se abrió; recargue antes de guardar")
    draft = validate_session(data)
    if store.key_taken(draft.kind, draft.number, draft.year, exclude=session_id):
        raise Conflict(_DUPLICATE)
    session = store.update_session(session_id, draft)
    store.record(
        actor.id,
        AuditEntry(
            "cdh_session.updated", "cdh_session", session.id, None, _changes(session)
        ),
    )
    return session


def calendar(store: SessionStore, account_id: UUID, year: int) -> list[CdhSession]:
    require_actor(store, account_id)
    return store.list_sessions(year)
