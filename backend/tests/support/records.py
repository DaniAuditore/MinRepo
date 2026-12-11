"""Request helpers shared by integration and BDD glue."""

from uuid import UUID, uuid4

from httpx2 import Response
from sqlalchemy import Engine

from tests.support.api import ApiAs

REQUEST = {
    "name": "Ensayo Salud",
    "item": "III",
    "context": "Seguimiento académico",
    "reference": "SIM/REF/1",
}


def as_(engine: Engine, accounts: dict[str, UUID], who: str) -> ApiAs:
    return ApiAs(engine, accounts[who])


def submit_request(
    engine: Engine, accounts: dict[str, UUID], who: str, **changes: object
) -> Response:
    return as_(engine, accounts, who).post(
        "/api/classification-requests",
        json={"operation_key": str(uuid4()), **REQUEST, **changes},
    )
