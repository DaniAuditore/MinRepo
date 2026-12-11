"""Glue for CU-05 (official @CU05 @CT02 scenario and CP-05-01..06)."""

from typing import Any
from uuid import UUID

from httpx2 import Response
from pytest_bdd import given, parsers, scenarios, then, when
from sqlalchemy import Engine, text

from tests.support.database import count
from tests.support.records import as_, submit_request

scenarios("../features/cu05_resolver_clasificacion.feature")


def decide(
    engine: Engine, accounts: dict[str, UUID], who: str, q1: str, body: dict
) -> Response:
    return as_(engine, accounts, who).post(
        f"/api/classification-requests/{q1}/decision", json=body
    )


@given("una solicitud con datos mínimos, año, sesión y sensibilidad aprobables")
def approvable_request(
    db_engine: Engine, accounts: dict[str, UUID], ctx: dict[str, Any]
) -> None:
    created = submit_request(
        db_engine, accounts, "F1", year=2025, session_id=str(ctx["sessions"]["S25"])
    )
    assert created.status_code == 201
    ctx["q1"] = created.json()["id"]
    ctx["approvals"] = []


@given("una solicitud Q1 pendiente de F1")
def pending_q1(
    db_engine: Engine, accounts: dict[str, UUID], ctx: dict[str, Any]
) -> None:
    ctx["q1"] = submit_request(db_engine, accounts, "F1").json()["id"]


@when("Dirección aprueba la solicitud")
@when("repite la misma operación de aprobación")
def direccion_approves(
    db_engine: Engine, accounts: dict[str, UUID], ctx: dict[str, Any]
) -> None:
    response = decide(
        db_engine,
        accounts,
        "D1",
        ctx["q1"],
        {"decision": "aprobar", "expected_revision": 1, "sensitivity": "baja"},
    )
    assert response.status_code == 200
    ctx["approvals"].append(response.json())


@then("existe una sola resolución creada por esa solicitud")
def single_resolution(db_engine: Engine, ctx: dict[str, Any]) -> None:
    assert count(db_engine, "resolution", "request_id = :id", id=ctx["q1"]) == 1
    assert len({a["resolution_id"] for a in ctx["approvals"]}) == 1
    assert [a["replayed"] for a in ctx["approvals"]] == [False, True]


@then("existe una sola primera versión Editable")
def single_editable_version(db_engine: Engine) -> None:
    assert count(db_engine, "resolution_version") == 1
    assert count(db_engine, "resolution_version", "work_state = 'Editable'") == 1


@then("la solicitud queda Aprobada y referencia la resolución creada")
def approved_and_linked(db_engine: Engine, ctx: dict[str, Any]) -> None:
    [approval] = ctx["approvals"]
    assert approval["request"]["status"] == "Aprobada"
    with db_engine.connect() as connection:
        origin = connection.execute(
            text("SELECT request_id FROM resolution WHERE id = :id"),
            {"id": approval["resolution_id"]},
        ).scalar_one()
    assert str(origin) == ctx["q1"]


@then("la primera versión Editable corresponde a 2025 y S25")
def first_version_period(db_engine: Engine, ctx: dict[str, Any]) -> None:
    with db_engine.connect() as connection:
        period = connection.execute(
            text("SELECT year, session_id, work_state FROM resolution_version")
        ).one()
    assert tuple(period) == (2025, ctx["sessions"]["S25"], "Editable")


@when(
    parsers.re(
        r'D1 decide "(?P<kind>\w+)" Q1 con observación "(?P<observation>[^"]*)"'
    ),
    target_fixture="response",
)
def d1_decides(
    db_engine: Engine,
    accounts: dict[str, UUID],
    ctx: dict[str, Any],
    kind: str,
    observation: str,
) -> Response:
    return decide(
        db_engine,
        accounts,
        "D1",
        ctx["q1"],
        {"decision": kind, "expected_revision": 1, "observation": observation},
    )


@when("F1 intenta aprobar Q1", target_fixture="response")
def f1_approves(
    db_engine: Engine, accounts: dict[str, UUID], ctx: dict[str, Any]
) -> Response:
    return decide(
        db_engine,
        accounts,
        "F1",
        ctx["q1"],
        {
            "decision": "aprobar",
            "expected_revision": 1,
            "sensitivity": "baja",
            "year": 2025,
            "session_id": str(ctx["sessions"]["S25"]),
        },
    )


@when(
    "D1 aprueba Q1 con sensibilidad baja y año 2025 sin sesión",
    target_fixture="response",
)
def approve_without_session(
    db_engine: Engine, accounts: dict[str, UUID], ctx: dict[str, Any]
) -> Response:
    return decide(
        db_engine,
        accounts,
        "D1",
        ctx["q1"],
        {
            "decision": "aprobar",
            "expected_revision": 1,
            "sensitivity": "baja",
            "year": 2025,
        },
    )


@then(parsers.parse('la decisión es rechazada indicando el campo "{field}"'))
def decision_rejected(response: Response, field: str) -> None:
    assert response.status_code == 422
    assert field in response.json()["detail"]["fields"]


@then("la decisión es denegada")
def decision_denied(response: Response) -> None:
    assert response.status_code == 403


@then("Q1 sigue Pendiente sin resolución creada")
def still_pending(
    db_engine: Engine, accounts: dict[str, UUID], ctx: dict[str, Any]
) -> None:
    detail = as_(db_engine, accounts, "D1").get(
        f"/api/classification-requests/{ctx['q1']}"
    )
    assert detail.json()["request"]["status"] == "Pendiente"
    assert count(db_engine, "resolution") == 0


@then(parsers.parse('Q1 queda "{status}" conservando el motivo "{reason}"'))
def decided_with_reason(
    response: Response,
    db_engine: Engine,
    accounts: dict[str, UUID],
    ctx: dict[str, Any],
    status: str,
    reason: str,
) -> None:
    assert response.status_code == 200
    detail = as_(db_engine, accounts, "F1").get(
        f"/api/classification-requests/{ctx['q1']}"
    )
    assert detail.json()["request"]["status"] == status
    assert detail.json()["decisions"][-1]["observation"] == reason
