"""F05 application operations (CU-08). The caller owns the transaction."""

from dataclasses import dataclass
from typing import Protocol
from uuid import UUID

from app.core.actor import ActorSource
from app.core.audit import AuditEntry
from app.versions.domain import (
    Revision,
    RevisionDraft,
    SaveInput,
    Tag,
    VersionDetail,
    WorkVersion,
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


def version_detail(
    store: VersionsStore, account_id: UUID, version_id: UUID
) -> VersionDetail:
    """CU-08 step 1: open the version with its current revision and history."""
    raise NotImplementedError


def revision(
    store: VersionsStore, account_id: UUID, version_id: UUID, number: int
) -> Revision:
    """RF-08.2: earlier revisions stay traceable."""
    raise NotImplementedError


def save_revision(
    store: VersionsStore, account_id: UUID, version_id: UUID, data: SaveInput
) -> Saved:
    """CU-08 steps 2-5, A1, A2, A4, F1-F3."""
    raise NotImplementedError


def list_tags(store: VersionsStore, account_id: UUID) -> list[Tag]:
    raise NotImplementedError


def create_tag(store: VersionsStore, account_id: UUID, name: str | None) -> Tag:
    """CU-08 A3 and A5: Dirección maintains the catalog."""
    raise NotImplementedError
