"""Glue for CU-06 (CP-06-01..03)."""

from typing import Any
from uuid import UUID, uuid4

from httpx2 import Response
from pytest_bdd import parsers, scenarios, then, when
from sqlalchemy import Engine, text

from tests.support.records import as_

scenarios("../features/cu06_crear_resolucion.feature")


@when(
    parsers.re(
        r'(?P<who>\w+) crea directamente "(?P<name>[^"]*)" ítem "(?P<item>[^"]*)" '
        r'con sensibilidad "(?P<sensitivity>[^"]*)" para (?P<year>\d+) y (?P<session>S\d+)'
    ),
    target_fixture="response",
)
def create_directly(
    db_engine: Engine,
    accounts: dict[str, UUID],
    ctx: dict[str, Any],
    who: str,
    name: str,
    item: str,
    sensitivity: str,
    year: str,
    session: str,
) -> Response:
    return as_(db_engine, accounts, who).post(
        "/api/resolutions",
        json={
            "operation_key": str(uuid4()),
            "name": name,
            "item": item,
            "context": "Seguimiento académico",
            "reference": "SIM/REF/2",
            "sensitivity": sensitivity or None,
            "year": int(year),
            "session_id": str(ctx["sessions"][session]),
        },
    )


@then("existe una resolución media con su versión Editable 2025/S25")
def created(response: Response, db_engine: Engine, ctx: dict[str, Any]) -> None:
    assert response.status_code == 201
    with db_engine.connect() as connection:
        row = connection.execute(
            text(
                "SELECT r.sensitivity, v.year, v.session_id, v.work_state "
                "FROM resolution r JOIN resolution_version v ON v.resolution_id = r.id"
            )
        ).one()
    assert tuple(row) == ("media", 2025, ctx["sessions"]["S25"], "Editable")


@then("la resolución no proviene de una solicitud ni queda certificada")
def not_certified(response: Response) -> None:
    body = response.json()
    assert body["request_id"] is None
    assert [v["work_state"] for v in body["versions"]] == ["Editable"]


@then(parsers.parse('el alta es rechazada indicando el campo "{field}"'))
def rejected(response: Response, field: str) -> None:
    assert response.status_code == 422
    assert field in response.json()["detail"]["fields"]


@then("el alta es denegada")
def denied(response: Response) -> None:
    assert response.status_code == 403
