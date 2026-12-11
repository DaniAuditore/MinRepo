"""Glue for CU-16: drives the real API against isolated PostgreSQL."""

from uuid import UUID

from httpx2 import Response
from pytest_bdd import given, parsers, scenarios, then, when
from sqlalchemy import Engine

from tests.support.api import ApiAs
from tests.support.database import count

scenarios("../features/cu16_sesiones.feature")


@given(parsers.re(r"que (?P<actor>\w+) es un (?:funcionario|practicante ACADE) activo"))
def active_account(accounts: dict[str, UUID], actor: str) -> None:
    assert actor in accounts


@when(
    parsers.re(
        r"(?P<actor>\w+) registra la sesión extraordinaria (?P<number>\d+) del año "
        r'(?P<year>\d+) con tema "(?P<topic>[^"]*)" y fechas Por confirmar'
    ),
    target_fixture="response",
)
def register_extraordinary(
    db_engine: Engine,
    accounts: dict[str, UUID],
    actor: str,
    number: str,
    year: str,
    topic: str,
) -> Response:
    return ApiAs(db_engine, accounts[actor]).post(
        "/api/cdh-sessions",
        json={
            "kind": "Extraordinaria",
            "number": int(number),
            "year": int(year),
            "topic": topic,
            "date_status": "Por confirmar",
        },
    )


@when(
    parsers.re(
        r"(?P<actor>\w+) registra la sesión ordinaria (?P<number>\d+) del año "
        r'(?P<year>\d+) del "(?P<start>[^"]+)" al "(?P<end>[^"]+)"'
    ),
    target_fixture="response",
)
def register_ordinary(
    db_engine: Engine,
    accounts: dict[str, UUID],
    actor: str,
    number: str,
    year: str,
    start: str,
    end: str,
) -> Response:
    return ApiAs(db_engine, accounts[actor]).post(
        "/api/cdh-sessions",
        json={
            "kind": "Ordinaria",
            "number": int(number),
            "year": int(year),
            "date_status": "Confirmadas",
            "starts_on": start,
            "ends_on": end,
        },
    )


@then("la sesión queda registrada")
def session_registered(response: Response, db_engine: Engine) -> None:
    assert response.status_code == 201
    assert count(db_engine, "cdh_session") == 1


@then(
    "el calendario de 2026 muestra la sesión con fechas Por confirmar y sin fecha real"
)
def calendar_shows_unconfirmed(db_engine: Engine, accounts: dict[str, UUID]) -> None:
    listed = ApiAs(db_engine, accounts["F1"]).get("/api/cdh-sessions?year=2026")
    [session] = listed.json()
    assert session["date_status"] == "Por confirmar"
    assert session["starts_on"] is None and session["ends_on"] is None


@then(parsers.parse('la operación es rechazada indicando el campo "{field}"'))
def rejected_with_field(response: Response, field: str) -> None:
    assert response.status_code == 422
    assert field in response.json()["detail"]["fields"]


@then("la operación es denegada")
def denied(response: Response) -> None:
    assert response.status_code == 403


@then("no existe ninguna sesión registrada")
def no_session(db_engine: Engine) -> None:
    assert count(db_engine, "cdh_session") == 0
