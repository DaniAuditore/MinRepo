"""Glue for CU-04 (CP-04-01..04)."""

from typing import Any
from uuid import UUID

from httpx2 import Response
from pytest_bdd import given, parsers, scenarios, then, when
from sqlalchemy import Engine

from tests.support.database import count
from tests.support.records import REQUEST, as_, submit_request

scenarios("../features/cu04_solicitar_clasificacion.feature")


@when(
    parsers.re(
        r'(?P<who>\w+) solicita clasificación de "(?P<name>[^"]*)" ítem '
        r'"(?P<item>[^"]*)" con contexto "(?P<context>[^"]*)" y referencia '
        r'"(?P<reference>[^"]*)"'
    ),
    target_fixture="response",
)
def request_classification(
    db_engine: Engine,
    accounts: dict[str, UUID],
    who: str,
    name: str,
    item: str,
    context: str,
    reference: str,
) -> Response:
    return submit_request(
        db_engine,
        accounts,
        who,
        name=name,
        item=item,
        context=context,
        reference=reference,
    )


@then("la solicitud queda Pendiente para decisión de Dirección")
def pending_for_direccion(
    response: Response, db_engine: Engine, accounts: dict[str, UUID]
) -> None:
    assert response.status_code == 201
    assert response.json()["status"] == "Pendiente"
    queue = as_(db_engine, accounts, "D1").get("/api/classification-requests")
    assert [r["id"] for r in queue.json()] == [response.json()["id"]]


@then(parsers.parse('la solicitud es rechazada indicando el campo "{field}"'))
def request_rejected(response: Response, field: str) -> None:
    assert response.status_code == 422
    assert field in response.json()["detail"]["fields"]


@then("la solicitud es denegada")
def request_denied(response: Response) -> None:
    assert response.status_code == 403


@then("no existe ninguna solicitud registrada")
def no_request(db_engine: Engine) -> None:
    assert count(db_engine, "classification_request") == 0


@given(parsers.parse('que la solicitud Q1 de F1 fue devuelta por "{reason}"'))
def returned_request(
    db_engine: Engine, accounts: dict[str, UUID], ctx: dict[str, Any], reason: str
) -> None:
    q1 = submit_request(db_engine, accounts, "F1").json()
    returned = as_(db_engine, accounts, "D1").post(
        f"/api/classification-requests/{q1['id']}/decision",
        json={"decision": "devolver", "expected_revision": 1, "observation": reason},
    )
    assert returned.json()["request"]["status"] == "Devuelta"
    ctx["q1"] = q1["id"]


@when(
    parsers.parse('F1 corrige Q1 con la referencia "{reference}" y la reenvía'),
    target_fixture="response",
)
def correct_q1(
    db_engine: Engine, accounts: dict[str, UUID], ctx: dict[str, Any], reference: str
) -> Response:
    return as_(db_engine, accounts, "F1").put(
        f"/api/classification-requests/{ctx['q1']}",
        json={**REQUEST, "reference": reference, "expected_revision": 1},
    )


@then("Q1 vuelve a quedar Pendiente con la corrección trazada")
def resubmitted(
    response: Response,
    db_engine: Engine,
    accounts: dict[str, UUID],
    ctx: dict[str, Any],
) -> None:
    assert response.status_code == 200
    assert (response.json()["id"], response.json()["status"]) == (
        ctx["q1"],
        "Pendiente",
    )
    detail = as_(db_engine, accounts, "F1").get(
        f"/api/classification-requests/{ctx['q1']}"
    )
    assert [r["reference"] for r in detail.json()["revisions"]] == [
        "SIM/REF/1",
        "SIM/REF/3",
    ]


@then("un nuevo intento de F1 de editar Q1 es rechazado mientras está pendiente")
def pending_edit_denied(
    db_engine: Engine, accounts: dict[str, UUID], ctx: dict[str, Any]
) -> None:
    again = as_(db_engine, accounts, "F1").put(
        f"/api/classification-requests/{ctx['q1']}",
        json={**REQUEST, "reference": "SIM/REF/4", "expected_revision": 2},
    )
    assert again.status_code == 409
