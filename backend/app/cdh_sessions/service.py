"""CU-16 application operations. The caller owns the transaction."""

from typing import Protocol
from uuid import UUID

from app.cdh_sessions.domain import (
    CdhSession,
    SessionDraft,
    SessionInput,
    SessionKind,
)
from app.core.actor import ActorSource
from app.core.audit import AuditEntry


class SessionStore(ActorSource, Protocol):
    def key_taken(
        self, kind: SessionKind, number: int, year: int, exclude: UUID | None
    ) -> bool: ...

    def insert_session(self, draft: SessionDraft, actor_id: UUID) -> CdhSession: ...

    def lock_session(self, session_id: UUID) -> CdhSession | None: ...

    def update_session(self, session_id: UUID, draft: SessionDraft) -> CdhSession: ...

    def list_sessions(self, year: int) -> list[CdhSession]: ...

    def record(self, actor_id: UUID, entry: AuditEntry) -> None: ...


def register_session(
    store: SessionStore, account_id: UUID, data: SessionInput
) -> CdhSession:
    raise NotImplementedError


def update_session(
    store: SessionStore,
    account_id: UUID,
    session_id: UUID,
    expected_revision: int,
    data: SessionInput,
) -> CdhSession:
    raise NotImplementedError


def calendar(store: SessionStore, account_id: UUID, year: int) -> list[CdhSession]:
    raise NotImplementedError
