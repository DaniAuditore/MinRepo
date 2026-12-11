from collections.abc import Callable
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict, Field, StringConstraints
from sqlalchemy import Connection, Engine

from app.core.actor import Authorization, run_authorized
from app.core.database import get_engine
from app.records import version_service as service
from app.records.version_store import Tag, WorkRevision, list_tags

router = APIRouter(prefix="/api")
Database = Annotated[Engine, Depends(get_engine)]
LongText = Annotated[
    str,
    StringConstraints(strip_whitespace=True, max_length=4000, pattern=r"^[^\x00]*$"),
]


def _run[T](
    engine: Engine, authorize: Authorization, work: Callable[[Connection, UUID], T]
) -> T:
    with engine.begin() as db:
        return run_authorized(db, authorize, lambda actor: work(db, actor))


class ContentChanges(BaseModel):
    model_config = ConfigDict(extra="forbid")
    summary: LongText | None = None
    periodicity: LongText | None = None
    chile_core_group: bool | None = None
    core_group_composition: LongText | None = None
    state: Literal["Activa", "Inactiva", "Fusionada"] | None = None
    adopted_nomenclature: LongText | None = None
    historical_draft: LongText | None = None
    historical_draft_reason: LongText | None = None
    co_sponsorship: bool | None = None
    adoption: Literal["Consenso", "Votación"] | None = None
    chile_vote: Literal["A favor", "En contra", "Abstención", "No aplica"] | None = None
    vote_reason: LongText | None = None
    institutional_dialogue: LongText | None = None
    institutional_dialogue_reason: LongText | None = None
    tag_ids: Annotated[list[UUID], Field(max_length=100)] | None = None


class WorkBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_revision: Annotated[int, Field(ge=1)]
    changes: ContentChanges


class TagBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True, min_length=1, max_length=120, pattern=r"^[^\x00]+$"
        ),
    ]


@router.get("/versions/{version_id}/work")
def open_work(
    version_id: UUID, engine: Database, authorize: Authorization
) -> WorkRevision:
    return _run(
        engine, authorize, lambda db, actor: service.open_work(db, actor, version_id)
    )


@router.put("/versions/{version_id}/work")
def save_work(
    version_id: UUID, body: WorkBody, engine: Database, authorize: Authorization
) -> WorkRevision:
    changes = body.changes.model_dump(exclude_unset=True)
    return _run(
        engine,
        authorize,
        lambda db, actor: service.save_work(
            db, actor, version_id, body.expected_revision, changes
        ),
    )


@router.get("/tags")
def tags(engine: Database, authorize: Authorization) -> list[Tag]:
    return _run(engine, authorize, lambda db, _: list_tags(db))


@router.post("/tags", status_code=201)
def create_tag(body: TagBody, engine: Database, authorize: Authorization) -> Tag:
    return _run(
        engine, authorize, lambda db, actor: service.create_tag(db, actor, body.name)
    )
