"""Glue for CU-19 (CP-19-01..05), including the official Annex C scenario."""

from typing import Any
from uuid import UUID

from httpx import Response
from pytest_bdd import given, parsers, scenarios, then, when
from sqlalchemy import Engine, text

from tests.bdd.steps import task_steps
from tests.support.records import as_
from tests.support.tasks import task_body

scenarios("../features/cu19_revisar_cerrar_tareas.feature")

given(task_steps.RB_V25)(task_steps.resolution_rb)
then(task_steps.DENIED)(task_steps.denied)


def _act(
    engine: Engine,
    accounts: dict[str, UUID],
    ctx: dict[str, Any],
    who: str,
    path: str,
    **body: Any,
) -> Response:
    task = ctx["task"]
    response = as_(engine, accounts, who).post(
        f"/api/tasks/{task['id']}/{path}",
        json={"expected_revision": task["revision"], **body},
    )
    ctx["response"] = response
    if response.status_code == 200:
        ctx["task"] = response.json()
    return response


def _current(engine: Engine, accounts: dict[str, UUID], ctx: dict[str, Any]) -> dict:
    response = as_(engine, accounts, "D1").get(f"/api/tasks/{ctx['task']['id']}")
    assert response.status_code == 200
    return response.json()


@given(parsers.parse("una tarea En curso asignada a {who}"))
def task_in_course(
    db_engine: Engine, accounts: dict[str, UUID], ctx: dict[str, Any], who: str
) -> None:
    assigner = "F1"
    response = as_(db_engine, accounts, assigner).post(
        "/api/tasks", json=task_body(accounts[who], "version", ctx["objects"]["V25"][1])
    )
    assert response.status_code == 201, response.text
    ctx["task"] = response.json()
    assert ctx["task"]["status"] == "En curso"


@given(parsers.parse('A1 informa el avance "{note}"'))
def progress(
    db_engine: Engine, accounts: dict[str, UUID], ctx: dict[str, Any], note: str
) -> None:
    assert (
        _act(db_engine, accounts, ctx, "A1", "progress", note=note).status_code == 200
    )


@given("A1 reporta que terminó el trabajo")
@when("A1 reporta que terminó el trabajo")
def report_end(
    db_engine: Engine, accounts: dict[str, UUID], ctx: dict[str, Any]
) -> None:
    response = _act(db_engine, accounts, ctx, "A1", "completion-report")
    assert response.status_code == 200, response.text


@when("A1 intenta marcar directamente Completada")
def direct_close(
    db_engine: Engine, accounts: dict[str, UUID], ctx: dict[str, Any]
) -> None:
    _act(db_engine, accounts, ctx, "A1", "close")


@when("F1 aprueba el cierre de la tarea")
def approve(db_engine: Engine, accounts: dict[str, UUID], ctx: dict[str, Any]) -> None:
    response = _act(db_engine, accounts, ctx, "F1", "review", decision="aprobar")
    assert response.status_code == 200, response.text


@when("F1 devuelve la tarea sin observación")
def return_without_reason(
    db_engine: Engine, accounts: dict[str, UUID], ctx: dict[str, Any]
) -> None:
    _act(db_engine, accounts, ctx, "F1", "review", decision="devolver", observation="")


@when(parsers.parse('F1 devuelve la tarea con la observación "{observation}"'))
def return_with_reason(
    db_engine: Engine, accounts: dict[str, UUID], ctx: dict[str, Any], observation: str
) -> None:
    response = _act(
        db_engine,
        accounts,
        ctx,
        "F1",
        "review",
        decision="devolver",
        observation=observation,
    )
    assert response.status_code == 200, response.text


@when("F1 revisa y cierra su tarea")
def close_own(
    db_engine: Engine, accounts: dict[str, UUID], ctx: dict[str, Any]
) -> None:
    response = _act(db_engine, accounts, ctx, "F1", "close")
    assert response.status_code == 200, response.text


@then("la tarea queda Pendiente de revisión")
def pending_review(
    db_engine: Engine, accounts: dict[str, UUID], ctx: dict[str, Any]
) -> None:
    assert _current(db_engine, accounts, ctx)["status"] == "Pendiente de revisión"


@then("no queda Completada hasta la validación del funcionario")
def not_completed(
    db_engine: Engine, accounts: dict[str, UUID], ctx: dict[str, Any]
) -> None:
    detail = _current(db_engine, accounts, ctx)
    assert detail["status"] != "Completada"
    assert all(c["to_status"] != "Completada" for c in detail["status_changes"])


@then(
    parsers.parse(
        "la tarea queda Completada con revisor {reviewer} y responsable {owner}"
    )
)
def completed(
    db_engine: Engine,
    accounts: dict[str, UUID],
    ctx: dict[str, Any],
    reviewer: str,
    owner: str,
) -> None:
    detail = _current(db_engine, accounts, ctx)
    assert detail["status"] == "Completada"
    assert detail["assignee_id"] == str(accounts[owner])
    assert detail["status_changes"][-1]["actor_id"] == str(accounts[reviewer])


@then("la tarea sigue En curso")
def still_in_course(
    db_engine: Engine, accounts: dict[str, UUID], ctx: dict[str, Any]
) -> None:
    assert _current(db_engine, accounts, ctx)["status"] == "En curso"


@then(parsers.parse('la devolución es rechazada por el campo "{field}"'))
def rejected(ctx: dict[str, Any], field: str) -> None:
    assert ctx["response"].status_code == 422
    assert set(ctx["response"].json()["detail"]["fields"]) == {field}


@then(parsers.parse('conserva el avance "{note}" y el motivo "{reason}"'))
def keeps_progress(
    db_engine: Engine,
    accounts: dict[str, UUID],
    ctx: dict[str, Any],
    note: str,
    reason: str,
) -> None:
    detail = _current(db_engine, accounts, ctx)
    assert [p["note"] for p in detail["progress"]] == [note]
    assert detail["status_changes"][-1]["observation"] == reason


@then("V25 sigue Editable")
def v25_editable(db_engine: Engine, ctx: dict[str, Any]) -> None:
    with db_engine.connect() as connection:
        state = connection.execute(
            text("SELECT work_state FROM resolution_version WHERE id = :id"),
            {"id": ctx["objects"]["V25"][1]},
        ).scalar_one()
    assert state == "Editable"
