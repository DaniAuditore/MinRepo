from collections.abc import Callable
from datetime import datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy import Connection, Engine

from app.core.actor import Actor, Authorization, run_authorized
from app.core.database import get_engine
from app.core.errors import NotAuthenticated
from app.core.sql_actor import load_active_actor
from app.traceability import service
from app.traceability.repository import AuditFilter, EventPage, ObjectType

router = APIRouter(prefix="/api")
Database = Annotated[Engine, Depends(get_engine)]
Limit = Annotated[int, Query(ge=1, le=100)]
Before = Annotated[int | None, Query(ge=1)]


def _run(
    engine: Engine,
    authorize: Authorization,
    work: Callable[[Connection, Actor], EventPage],
) -> EventPage:
    with engine.begin() as db:

        def perform(account_id: UUID) -> EventPage:
            actor = load_active_actor(db, account_id)
            if actor is None:
                raise NotAuthenticated()
            return work(db, actor)

        return run_authorized(db, authorize, perform)


@router.get("/audit")
def audit(
    response: Response,
    engine: Database,
    authorize: Authorization,
    actor_id: UUID | None = None,
    object_type: ObjectType | None = None,
    object_id: UUID | None = None,
    start: Annotated[datetime | None, Query(alias="from")] = None,
    end: Annotated[datetime | None, Query(alias="to")] = None,
    before: Before = None,
    limit: Limit = 50,
) -> EventPage:
    response.headers["Cache-Control"] = "no-store"
    filters = AuditFilter(actor_id, object_type, object_id, start, end, before, limit)
    return _run(
        engine, authorize, lambda db, actor: service.global_audit(db, actor, filters)
    )


@router.get("/history/{kind}/{object_id}")
def history(
    kind: ObjectType,
    object_id: UUID,
    response: Response,
    engine: Database,
    authorize: Authorization,
    before: Before = None,
    limit: Limit = 50,
) -> EventPage:
    response.headers["Cache-Control"] = "no-store"
    filters = AuditFilter(before=before, limit=limit)
    return _run(
        engine,
        authorize,
        lambda db, actor: service.object_history(db, actor, kind, object_id, filters),
    )
