"""In-memory VersionsStore for unit tests. No business rule lives here."""

from datetime import UTC, datetime
from uuid import UUID, uuid4

from app.versions.domain import (
    Revision,
    RevisionDraft,
    Sensitivity,
    Tag,
    WorkState,
    WorkVersion,
)
from tests.unit.fakes import FakeActors


class FakeVersionsStore(FakeActors):
    def __init__(self) -> None:
        super().__init__()
        self.versions: dict[UUID, WorkVersion] = {}
        self.history: dict[UUID, list[Revision]] = {}
        self.keys: dict[UUID, tuple[UUID, UUID]] = {}
        self.catalog: dict[UUID, Tag] = {}
        # (version_id, account_id) -> task status
        self.task_status: dict[tuple[UUID, UUID], str] = {}
        self.locked: list[UUID] = []

    def add_version(
        self,
        sensitivity: Sensitivity = "baja",
        work_state: WorkState = "Editable",
        blocked: bool = False,
        author: UUID | None = None,
    ) -> UUID:
        version = WorkVersion(
            id=uuid4(),
            resolution_id=uuid4(),
            resolution_name="Ensayo Agua",
            item="III",
            sensitivity=sensitivity,
            blocked=blocked,
            year=2025,
            session_label="Ordinaria 01/2025",
            work_state=work_state,
        )
        self.versions[version.id] = version
        creator = author or uuid4()
        self.history[version.id] = [
            Revision(1, {}, (), creator, "D1", datetime.now(UTC))
        ]
        return version.id

    def give_task(
        self, version_id: UUID, account_id: UUID, status: str = "En curso"
    ) -> None:
        self.task_status[(version_id, account_id)] = status

    def add_tag(self, name: str) -> UUID:
        tag = Tag(uuid4(), name)
        self.catalog[tag.id] = tag
        return tag.id

    # VersionsStore
    def work_version(self, version_id: UUID, lock: bool = False) -> WorkVersion | None:
        if lock and version_id in self.versions:
            self.locked.append(version_id)
        return self.versions.get(version_id)

    def has_task(self, version_id: UUID, account_id: UUID, active_only: bool) -> bool:
        status = self.task_status.get((version_id, account_id))
        if active_only:
            return status == "En curso"
        return status in ("En curso", "Pendiente de revisión")

    def revisions(self, version_id: UUID) -> list[Revision]:
        return list(self.history[version_id])

    def revision_by_key(self, operation_key: UUID) -> tuple[UUID, UUID] | None:
        return self.keys.get(operation_key)

    def insert_revision(self, draft: RevisionDraft, author_id: UUID) -> None:
        tags = tuple(self.catalog[tag_id] for tag_id in draft.tag_ids)
        self.history[draft.version_id].append(
            Revision(
                draft.number,
                dict(draft.content),
                tags,
                author_id,
                f"author-{author_id.hex[:4]}",
                datetime.now(UTC),
            )
        )
        self.keys[draft.operation_key] = (draft.version_id, author_id)

    def tags(self) -> list[Tag]:
        return sorted(self.catalog.values(), key=lambda tag: tag.name.lower())

    def tag_named(self, name: str) -> Tag | None:
        return next(
            (tag for tag in self.catalog.values() if tag.name.lower() == name.lower()),
            None,
        )

    def insert_tag(self, name: str, author_id: UUID) -> Tag:
        tag = Tag(uuid4(), name)
        self.catalog[tag.id] = tag
        return tag
