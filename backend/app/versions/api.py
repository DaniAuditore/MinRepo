"""HTTP boundary for F05 (CU-08). One transaction per request; success only after commit."""

from collections.abc import Callable
from datetime import datetime
from typing import Annotated, Any, TypeVar
from uuid import UUID

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy import Engine

from app.core.actor import Authorization, run_authorized
from app.core.database import get_engine
from app.versions import service
from app.versions.domain import Revision, SaveInput, Tag, VersionDetail
from app.versions.repository import SqlVersionsStore
from app.versions.service import VersionsStore

T = TypeVar("T")
Transactor = Callable[[Callable[[VersionsStore, UUID], T]], T]

router = APIRouter(tags=["versions"])


def versions_transactor(
    authorize: Authorization, engine: Annotated[Engine, Depends(get_engine)]
) -> Transactor:
    """Authenticate the session inside the same transaction (ADR 007)."""

    def run(work: Callable[[VersionsStore, UUID], T]) -> T:
        with engine.begin() as connection:
            store = SqlVersionsStore(connection)
            return run_authorized(
                connection, authorize, lambda account: work(store, account)
            )

    return run


Run = Annotated[Transactor, Depends(versions_transactor)]


class SaveBody(BaseModel):
    operation_key: UUID
    expected_revision: int
    content: dict[str, Any] = Field(default_factory=dict)
    tag_ids: list[UUID] = Field(default_factory=list)

    def to_input(self) -> SaveInput:
        return SaveInput(
            operation_key=self.operation_key,
            expected_revision=self.expected_revision,
            content=self.content,
            tag_ids=tuple(self.tag_ids),
        )


class TagBody(BaseModel):
    name: str | None = None


class TagView(BaseModel):
    id: UUID
    name: str

    @classmethod
    def of(cls, tag: Tag) -> "TagView":
        return cls(id=tag.id, name=tag.name)


class RevisionView(BaseModel):
    number: int
    content: dict[str, Any]
    tags: list[TagView]
    author_identifier: str
    created_at: datetime

    @classmethod
    def of(cls, revision: Revision) -> "RevisionView":
        return cls(
            number=revision.number,
            content=revision.content,
            tags=[TagView.of(tag) for tag in revision.tags],
            author_identifier=revision.author_identifier,
            created_at=revision.created_at,
        )


class HistoryEntry(BaseModel):
    number: int
    author_identifier: str
    created_at: datetime


class VersionView(BaseModel):
    """Sensitivity is not exposed; it only governs access on the server."""

    id: UUID
    resolution_id: UUID
    resolution_name: str
    item: str
    year: int
    session_label: str
    work_state: str
    revision: int
    content: dict[str, Any]
    tags: list[TagView]
    author_identifier: str
    saved_at: datetime
    history: list[HistoryEntry]
    editable_by_me: bool

    @classmethod
    def of(cls, detail: VersionDetail) -> "VersionView":
        version, current = detail.version, detail.current
        return cls(
            id=version.id,
            resolution_id=version.resolution_id,
            resolution_name=version.resolution_name,
            item=version.item,
            year=version.year,
            session_label=version.session_label,
            work_state=version.work_state,
            revision=current.number,
            content=current.content,
            tags=[TagView.of(tag) for tag in current.tags],
            author_identifier=current.author_identifier,
            saved_at=current.created_at,
            history=[
                HistoryEntry(
                    number=r.number,
                    author_identifier=r.author_identifier,
                    created_at=r.created_at,
                )
                for r in detail.history
            ],
            editable_by_me=detail.editable_by_me,
        )


@router.get("/api/versions/{version_id}")
def version_detail(version_id: UUID, run: Run) -> VersionView:
    detail = run(
        lambda store, account: service.version_detail(store, account, version_id)
    )
    return VersionView.of(detail)


@router.get("/api/versions/{version_id}/revisions/{number}")
def revision(version_id: UUID, number: int, run: Run) -> RevisionView:
    found = run(
        lambda store, account: service.revision(store, account, version_id, number)
    )
    return RevisionView.of(found)


@router.put("/api/versions/{version_id}/content")
def save_content(version_id: UUID, body: SaveBody, run: Run) -> VersionView:
    """200 for a new revision and for a replay of the same operation key."""
    saved = run(
        lambda store, account: service.save_revision(
            store, account, version_id, body.to_input()
        )
    )
    return VersionView.of(saved.detail)


@router.get("/api/tags")
def list_tags(run: Run) -> list[TagView]:
    return [TagView.of(tag) for tag in run(service.list_tags)]


@router.post("/api/tags", status_code=201)
def create_tag(body: TagBody, run: Run) -> TagView:
    tag = run(lambda store, account: service.create_tag(store, account, body.name))
    return TagView.of(tag)
