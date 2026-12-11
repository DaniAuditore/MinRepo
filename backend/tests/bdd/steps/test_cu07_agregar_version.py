"""Glue for CU-07 (CP-07-01..04)."""

from typing import Any
from uuid import UUID, uuid4

from httpx2 import Response
from pytest_bdd import given, parsers, scenarios, then, when
from sqlalchemy import Engine, text

from tests.support.database import count
from tests.support.records import as_

scenarios("../features/cu07_agregar_version.feature")


def periods(engine: Engine) -> list[tuple]:
    with engine.connect() as connection:
        return [
            tuple(row)
            for row in connection.execute(
                text(
                    "SELECT id, year, session_id, work_state, created_at "
                    "FROM resolution_version ORDER BY year"
                )
            )
        ]


@given(parsers.parse('la resolución baja RB "{name}" con su versión V25 de 2025 y S25'))
def resolution_rb(
    db_engine: Engine, accounts: dict[str, UUID], ctx: dict[str, Any], name: str
) -> None:
    created = as_(db_engine, accounts, "D1").post(
        "/api/resolutions",
        json={
            "operation_key": str(uuid4()),
            "name": name,
            "item": "III",
            "context": "Seguimiento académico del agua",
            "reference": "SIM/REF/2",
            "sensitivity": "baja",
            "year": 2025,
            "session_id": str(ctx["sessions"]["S25"]),
        },
    )
    assert created.status_code == 201
    ctx["rb"] = created.json()["id"]
    ctx["v25"] = periods(db_engine)[0]


def add_version(
    engine: Engine,
    accounts: dict[str, UUID],
    who: str,
    rb: str,
    year: int,
    session: str,
) -> Response:
    return as_(engine, accounts, who).post(
        f"/api/resolutions/{rb}/versions", json={"year": year, "session_id": session}
    )


@when(
    parsers.re(
        r"(?P<who>\w+) agrega a RB la versión del año (?P<year>\d+) "
        r"y la sesión (?P<session>S\d+)$"
    ),
    target_fixture="response",
)
def add_existing_session(
    db_engine: Engine,
    accounts: dict[str, UUID],
    ctx: dict[str, Any],
    who: str,
    year: str,
    session: str,
) -> Response:
    return add_version(
        db_engine, accounts, who, ctx["rb"], int(year), str(ctx["sessions"][session])
    )


@when(
    parsers.parse(
        "F1 agrega a RB la versión del año {year:d} y una sesión SX inexistente"
    ),
    target_fixture="response",
)
def add_missing_session(
    db_engine: Engine, accounts: dict[str, UUID], ctx: dict[str, Any], year: int
) -> Response:
    return add_version(db_engine, accounts, "F1", ctx["rb"], year, str(uuid4()))


@then("RB tiene una sola versión Editable para 2024 y S24")
def added(response: Response, db_engine: Engine, ctx: dict[str, Any]) -> None:
    assert response.status_code == 201
    matching = [
        p for p in periods(db_engine) if (p[1], p[2]) == (2024, ctx["sessions"]["S24"])
    ]
    assert len(matching) == 1 and matching[0][3] == "Editable"


@then("la versión V25 permanece sin cambios")
def v25_unchanged(db_engine: Engine, ctx: dict[str, Any]) -> None:
    assert ctx["v25"] in periods(db_engine)


@then("la versión es rechazada por duplicada")
def duplicate(response: Response) -> None:
    assert response.status_code == 409


@then("la versión es denegada")
def denied(response: Response) -> None:
    assert response.status_code == 403


@then(parsers.parse('la versión es rechazada indicando el campo "{field}"'))
def rejected(response: Response, field: str) -> None:
    assert response.status_code == 422
    assert field in response.json()["detail"]["fields"]


@then("RB conserva una sola versión para 2025 y S25")
def single_v25(db_engine: Engine, ctx: dict[str, Any]) -> None:
    assert periods(db_engine) == [ctx["v25"]]
    assert count(db_engine, "resolution_version") == 1
