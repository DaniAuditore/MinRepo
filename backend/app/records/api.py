"""HTTP boundary for F03. One transaction per request; success only after commit."""

from collections.abc import Callable
from datetime import datetime
from typing import Annotated, TypeVar
from uuid import UUID

from fastapi import APIRouter, Depends, Response
from pydantic import BaseModel
from sqlalchemy import Engine

from app.core.actor import Authorization, run_authorized
from app.core.database import get_engine
from app.records import service
from app.records.domain import (
    ClassificationRequest,
    DecisionInput,
    DirectInput,
    RequestInput,
    Resolution,
)
from app.records.repository import SqlRecordsStore
from app.records.service import RecordsStore

T = TypeVar("T")
Transactor = Callable[[Callable[[RecordsStore, UUID], T]], T]

router = APIRouter(tags=["records"])


def records_transactor(
    authorize: Authorization, engine: Annotated[Engine, Depends(get_engine)]
) -> Transactor:
    def run(work: Callable[[RecordsStore, UUID], T]) -> T:
        with engine.begin() as connection:
            store = SqlRecordsStore(connection)
            return run_authorized(
                connection, authorize, lambda account: work(store, account)
            )

    return run


Run = Annotated[Transactor, Depends(records_transactor)]


class RequestBody(BaseModel):
    name: str | None = None
    item: str | None = None
    context: str | None = None
    reference: str | None = None
    year: int | None = None
    session_id: UUID | None = None

    def to_input(self) -> RequestInput:
        return RequestInput(
            name=self.name,
            item=self.item,
            context=self.context,
            reference=self.reference,
            year=self.year,
            session_id=self.session_id,
        )


class SubmitBody(RequestBody):
    operation_key: UUID


class CorrectBody(RequestBody):
    expected_revision: int


class DecisionBody(BaseModel):
    decision: str | None = None
    expected_revision: int
    observation: str | None = None
    sensitivity: str | None = None
    year: int | None = None
    session_id: UUID | None = None


class RequestView(BaseModel):
    id: UUID
    author_id: UUID
    name: str
    item: str
    context: str
    reference: str
    year: int | None
    session_id: UUID | None
    status: str
    revision: int

    @classmethod
    def of(cls, request: ClassificationRequest) -> "RequestView":
        return cls(**vars(request))


class RevisionView(BaseModel):
    revision: int
    name: str
    item: str
    context: str
    reference: str
    year: int | None
    session_id: UUID | None
    submitted_at: datetime


class DecisionView(BaseModel):
    request_revision: int
    decision: str
    observation: str | None
    decided_by: UUID
    decided_at: datetime


class RequestDetailView(BaseModel):
    request: RequestView
    revisions: list[RevisionView]
    decisions: list[DecisionView]


class DecisionResultView(BaseModel):
    request: RequestView
    resolution_id: UUID | None
    version_id: UUID | None
    replayed: bool


@router.post("/api/classification-requests", status_code=201)
def submit(body: SubmitBody, run: Run, response: Response) -> RequestView:
    submitted = run(
        lambda store, account: service.submit_request(
            store, account, body.operation_key, body.to_input()
        )
    )
    if submitted.replayed:
        response.status_code = 200
    return RequestView.of(submitted.request)


@router.get("/api/classification-requests")
def list_requests(run: Run) -> list[RequestView]:
    requests = run(lambda store, account: service.list_requests(store, account))
    return [RequestView.of(request) for request in requests]


@router.get("/api/classification-requests/{request_id}")
def request_detail(request_id: UUID, run: Run) -> RequestDetailView:
    detail = run(
        lambda store, account: service.request_detail(store, account, request_id)
    )
    return RequestDetailView(
        request=RequestView.of(detail.request),
        revisions=[RevisionView(**vars(r)) for r in detail.revisions],
        decisions=[DecisionView(**vars(d)) for d in detail.decisions],
    )


@router.put("/api/classification-requests/{request_id}")
def correct(request_id: UUID, body: CorrectBody, run: Run) -> RequestView:
    corrected = run(
        lambda store, account: service.correct_request(
            store, account, request_id, body.expected_revision, body.to_input()
        )
    )
    return RequestView.of(corrected)


@router.post("/api/classification-requests/{request_id}/decision")
def decide(request_id: UUID, body: DecisionBody, run: Run) -> DecisionResultView:
    data = DecisionInput(**body.model_dump())
    result = run(
        lambda store, account: service.decide_request(store, account, request_id, data)
    )
    return DecisionResultView(
        request=RequestView.of(result.request),
        resolution_id=result.resolution_id,
        version_id=result.version_id,
        replayed=result.replayed,
    )


class DirectBody(BaseModel):
    operation_key: UUID
    name: str | None = None
    item: str | None = None
    context: str | None = None
    reference: str | None = None
    sensitivity: str | None = None
    year: int | None = None
    session_id: UUID | None = None


class VersionView(BaseModel):
    id: UUID
    year: int
    session_id: UUID
    session_label: str
    work_state: str


class ResolutionView(BaseModel):
    id: UUID
    name: str
    item: str
    context: str
    reference: str
    sensitivity: str
    lifecycle: str
    locked: bool
    request_id: UUID | None
    versions: list[VersionView]

    @classmethod
    def of(cls, resolution: Resolution) -> "ResolutionView":
        return cls(
            **{**vars(resolution), "versions": [vars(v) for v in resolution.versions]}
        )


@router.post("/api/resolutions", status_code=201)
def create_direct(body: DirectBody, run: Run, response: Response) -> ResolutionView:
    data = DirectInput(**body.model_dump(exclude={"operation_key"}))
    created = run(
        lambda store, account: service.create_direct(
            store, account, body.operation_key, data
        )
    )
    if created.replayed:
        response.status_code = 200
    return ResolutionView.of(created.resolution)


@router.get("/api/resolutions")
def list_resolutions(run: Run) -> list[ResolutionView]:
    resolutions = run(lambda store, account: service.list_resolutions(store, account))
    return [ResolutionView.of(resolution) for resolution in resolutions]


@router.get("/api/resolutions/{resolution_id}")
def resolution_detail(resolution_id: UUID, run: Run) -> ResolutionView:
    resolution = run(
        lambda store, account: service.resolution_detail(store, account, resolution_id)
    )
    return ResolutionView.of(resolution)


class PeriodBody(BaseModel):
    year: int | None = None
    session_id: UUID | None = None


@router.post("/api/resolutions/{resolution_id}/versions", status_code=201)
def add_period(resolution_id: UUID, body: PeriodBody, run: Run) -> VersionView:
    version = run(
        lambda store, account: service.add_period(
            store, account, resolution_id, body.year, body.session_id
        )
    )
    return VersionView(**vars(version))
