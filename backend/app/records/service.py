"""F03 application operations. The caller owns the transaction (one per request)."""

from dataclasses import dataclass
from typing import Protocol
from uuid import UUID

from app.cdh_sessions.domain import CdhSession
from app.core.actor import ActorSource
from app.core.audit import AuditEntry
from app.records.domain import (
    ClassificationRequest,
    Decision,
    DecisionInput,
    DecisionKind,
    Period,
    RequestDraft,
    RequestInput,
    RequestRevision,
    ResolutionDraft,
    Sensitivity,
)


class RecordsStore(ActorSource, Protocol):
    def record(self, actor_id: UUID, entry: AuditEntry) -> None: ...

    def get_session(self, session_id: UUID) -> CdhSession | None: ...

    def request_by_key(self, key: UUID) -> ClassificationRequest | None: ...

    def insert_request(
        self, draft: RequestDraft, author_id: UUID, key: UUID
    ) -> ClassificationRequest | None: ...

    def lock_request(self, request_id: UUID) -> ClassificationRequest | None: ...

    def request_history(
        self, request_id: UUID
    ) -> tuple[tuple[RequestRevision, ...], tuple[Decision, ...]]: ...

    def list_requests(self, author_id: UUID | None) -> list[ClassificationRequest]: ...

    def correct_request(
        self, request_id: UUID, draft: RequestDraft, actor_id: UUID
    ) -> ClassificationRequest: ...

    def save_decision(
        self,
        request: ClassificationRequest,
        kind: DecisionKind,
        actor_id: UUID,
        observation: str | None,
        sensitivity: Sensitivity | None,
        period: Period | None,
    ) -> ClassificationRequest: ...

    def approval_of(self, request_id: UUID) -> tuple[UUID, UUID] | None: ...

    def insert_resolution(
        self,
        draft: ResolutionDraft,
        actor_id: UUID,
        request_id: UUID | None,
        key: UUID | None,
    ) -> UUID | None: ...

    def insert_version(
        self, resolution_id: UUID, period: Period, actor_id: UUID
    ) -> UUID | None: ...


@dataclass(frozen=True)
class Submitted:
    request: ClassificationRequest
    replayed: bool


@dataclass(frozen=True)
class RequestDetail:
    request: ClassificationRequest
    revisions: tuple[RequestRevision, ...]
    decisions: tuple[Decision, ...]


@dataclass(frozen=True)
class DecisionResult:
    request: ClassificationRequest
    resolution_id: UUID | None
    version_id: UUID | None
    replayed: bool


def submit_request(
    store: RecordsStore, account_id: UUID, key: UUID, data: RequestInput
) -> Submitted:
    raise NotImplementedError


def correct_request(
    store: RecordsStore,
    account_id: UUID,
    request_id: UUID,
    expected_revision: int,
    data: RequestInput,
) -> ClassificationRequest:
    raise NotImplementedError


def list_requests(store: RecordsStore, account_id: UUID) -> list[ClassificationRequest]:
    raise NotImplementedError


def request_detail(
    store: RecordsStore, account_id: UUID, request_id: UUID
) -> RequestDetail:
    raise NotImplementedError


def decide_request(
    store: RecordsStore, account_id: UUID, request_id: UUID, data: DecisionInput
) -> DecisionResult:
    raise NotImplementedError
