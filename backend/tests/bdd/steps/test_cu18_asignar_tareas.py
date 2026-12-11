"""Glue for CU-18 (CP-18-01..04): real API and isolated PostgreSQL."""

from typing import Any
from uuid import UUID

from pytest_bdd import given, parsers, scenarios, then, when
from sqlalchemy import Engine

from tests.support.database import count
from tests.support.records import as_
from tests.support.tasks import create_resolution, task_body

scenarios("../features/cu18_asignar_tareas.feature")


@given("la resolución baja RB con su versión V25 Editable")
def resolution_rb(
    db_engine: Engine, accounts: dict[str, UUID], ctx: dict[str, Any]
) -> None:
    body = create_resolution(db_engine, accounts, ctx, "RB", "Ensayo Agua", "baja")
    ctx["objects"] = {
        "RB": ("resolution", body["id"]),
        "V25": ("version", body["versions"][0]["id"]),
    }


@given("la resolución media RM")
def resolution_rm(
    db_engine: Engine, accounts: dict[str, UUID], ctx: dict[str, Any]
) -> None:
    body = create_resolution(
        db_engine, accounts, ctx, "RM", "Ensayo Educación", "media"
    )
    ctx["objects"]["RM"] = ("resolution", body["id"])


def _save(
    engine: Engine,
    accounts: dict[str, UUID],
    ctx: dict[str, Any],
    who: str,
    assignee: str,
    target: str,
    **changes: Any,
) -> None:
    object_type, object_id = ctx["objects"][target]
    ctx["response"] = as_(engine, accounts, who).post(
        "/api/tasks",
        json=task_body(accounts[assignee], object_type, object_id, **changes),
    )


@when(
    parsers.parse(
        "{who} intenta guardar la tarea F-T para {assignee} sobre {target} sin título"
    )
)
def save_without_title(
    db_engine: Engine,
    accounts: dict[str, UUID],
    ctx: dict[str, Any],
    who: str,
    assignee: str,
    target: str,
) -> None:
    _save(db_engine, accounts, ctx, who, assignee, target, title=None)


@when(parsers.parse("{who} guarda la tarea F-T para {assignee} sobre {target}"))
def save_task(
    db_engine: Engine,
    accounts: dict[str, UUID],
    ctx: dict[str, Any],
    who: str,
    assignee: str,
    target: str,
) -> None:
    _save(db_engine, accounts, ctx, who, assignee, target)
    if ctx["response"].status_code == 201:
        ctx["task"] = ctx["response"].json()


@then(parsers.parse('la tarea es rechazada por el campo "{field}"'))
def rejected_field(ctx: dict[str, Any], field: str) -> None:
    assert ctx["response"].status_code == 422
    assert set(ctx["response"].json()["detail"]["fields"]) == {field}


@then("la operación es denegada")
def denied(ctx: dict[str, Any]) -> None:
    assert ctx["response"].status_code == 403


@then("no existe ninguna tarea")
def no_task(db_engine: Engine) -> None:
    assert count(db_engine, "task") == 0


@then(
    parsers.parse(
        "existe una tarea En curso con responsable {assignee} y objeto {target}"
    )
)
def task_exists(
    db_engine: Engine,
    accounts: dict[str, UUID],
    ctx: dict[str, Any],
    assignee: str,
    target: str,
) -> None:
    assert ctx["response"].status_code == 201, ctx["response"].text
    task = ctx["task"]
    object_type, object_id = ctx["objects"][target]
    assert task["status"] == "En curso"
    assert (task["assignee_id"], task["object_type"], task["object_id"]) == (
        str(accounts[assignee]),
        object_type,
        object_id,
    )
    assert count(db_engine, "task") == 1


@then("la tarea no tiene fecha límite")
def no_due_date(ctx: dict[str, Any]) -> None:
    assert ctx["task"]["due_date"] is None


@when(parsers.parse('A1 informa el avance "{note}"'))
def report_progress(
    db_engine: Engine, accounts: dict[str, UUID], ctx: dict[str, Any], note: str
) -> None:
    task = ctx["task"]
    response = as_(db_engine, accounts, "A1").post(
        f"/api/tasks/{task['id']}/progress",
        json={"expected_revision": task["revision"], "note": note},
    )
    assert response.status_code == 200, response.text
    ctx["task"] = response.json()


@then(parsers.parse('{who} consulta la tarea con el avance "{note}" de {author}'))
def consult_progress(
    db_engine: Engine,
    accounts: dict[str, UUID],
    ctx: dict[str, Any],
    who: str,
    note: str,
    author: str,
) -> None:
    response = as_(db_engine, accounts, who).get(f"/api/tasks/{ctx['task']['id']}")
    assert response.status_code == 200
    ctx["detail"] = response.json()
    assert [(p["note"], p["author_id"]) for p in ctx["detail"]["progress"]] == [
        (note, str(accounts[author]))
    ]


@then(parsers.parse("el historial registra la asignación de {assignee} por {assigner}"))
def assignment_history(
    db_engine: Engine,
    accounts: dict[str, UUID],
    ctx: dict[str, Any],
    assignee: str,
    assigner: str,
) -> None:
    detail = (
        as_(db_engine, accounts, assigner).get(f"/api/tasks/{ctx['task']['id']}").json()
    )
    assert [(a["assignee_id"], a["assigned_by"]) for a in detail["assignments"]] == [
        (str(accounts[assignee]), str(accounts[assigner]))
    ]
