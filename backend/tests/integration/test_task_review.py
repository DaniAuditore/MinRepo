"""CU-19 with real PostgreSQL. CP-19-01..05 (SRS pp. 74-75); RN-11 (p. 20).

Closing a task must not certify content: V25 stays Editable throughout.
"""

from typing import Any
from uuid import UUID, uuid4

import pytest
from httpx import Response
from sqlalchemy import Engine, text

from tests.support.api import ApiAs
from tests.support.database import audit_actions, count, seed_sessions
from tests.support.tasks import task_body


@pytest.fixture
def world(db_engine: Engine, accounts: dict[str, UUID]) -> dict[str, Any]:
    ids: dict[str, Any] = dict(accounts)
    ids.update(seed_sessions(db_engine, accounts["D1"]))
    response = ApiAs(db_engine, accounts["D1"]).post(
        "/api/resolutions",
        json={
            "operation_key": str(uuid4()),
            "name": "Ensayo Agua",
            "item": "III",
            "context": "Seguimiento académico del agua",
            "reference": "SIM/REF/RB",
            "sensitivity": "baja",
            "year": 2025,
            "session_id": str(ids["S25"]),
        },
    )
    assert response.status_code == 201, response.text
    ids["V25"] = response.json()["versions"][0]["id"]
    return ids


def assign(engine: Engine, world: dict[str, Any], by: str, to: str) -> dict:
    response = ApiAs(engine, world[by]).post(
        "/api/tasks", json=task_body(world[to], "version", world["V25"])
    )
    assert response.status_code == 201, response.text
    return response.json()


def act(
    engine: Engine,
    world: dict[str, Any],
    who: str,
    task: dict,
    path: str,
    revision: int,
    **body: Any,
) -> Response:
    return ApiAs(engine, world[who]).post(
        f"/api/tasks/{task['id']}/{path}", json={"expected_revision": revision, **body}
    )


def state(engine: Engine, task: dict) -> tuple[str, int]:
    with engine.connect() as connection:
        row = connection.execute(
            text("SELECT status, revision FROM task WHERE id = :id"), {"id": task["id"]}
        ).one()
    return row.status, row.revision


def v25_state(engine: Engine, world: dict[str, Any]) -> str:
    with engine.connect() as connection:
        return connection.execute(
            text("SELECT work_state FROM resolution_version WHERE id = :id"),
            {"id": world["V25"]},
        ).scalar_one()


def test_cp_19_01_report_then_approve_without_certifying(
    db_engine: Engine, world: dict[str, Any]
) -> None:
    t_a = assign(db_engine, world, "F1", "A1")
    assert (
        act(
            db_engine, world, "A1", t_a, "progress", 1, note="Ficha revisada"
        ).status_code
        == 200
    )
    reported = act(db_engine, world, "A1", t_a, "completion-report", 2)
    assert reported.status_code == 200, reported.text
    assert reported.json()["status"] == "Pendiente de revisión"
    approved = act(db_engine, world, "F1", t_a, "review", 3, decision="aprobar")
    assert approved.status_code == 200, approved.text
    assert approved.json()["status"] == "Completada"

    detail = ApiAs(db_engine, world["F1"]).get(f"/api/tasks/{t_a['id']}").json()
    assert detail["assignee_id"] == str(world["A1"])
    assert [(c["to_status"], c["actor_id"]) for c in detail["status_changes"]] == [
        ("En curso", str(world["F1"])),
        ("Pendiente de revisión", str(world["A1"])),
        ("Completada", str(world["F1"])),
    ]
    assert [p["author_id"] for p in detail["progress"]] == [str(world["A1"])]
    assert v25_state(db_engine, world) == "Editable"
    assert audit_actions(db_engine, "task")[-2:] == [
        "task.completion_reported",
        "task.closed",
    ]


def test_cp_19_02_direct_close_by_practicante_is_denied(
    db_engine: Engine, world: dict[str, Any]
) -> None:
    t_a = assign(db_engine, world, "F1", "A1")
    response = act(db_engine, world, "A1", t_a, "close", 1)
    assert response.status_code == 403
    assert state(db_engine, t_a) == ("En curso", 1)
    assert count(db_engine, "task_status_change", "to_status = 'Completada'") == 0


def test_cp_19_03_return_without_observation_keeps_state(
    db_engine: Engine, world: dict[str, Any]
) -> None:
    t_a = assign(db_engine, world, "F1", "A1")
    act(db_engine, world, "A1", t_a, "completion-report", 1)
    response = act(
        db_engine, world, "F1", t_a, "review", 2, decision="devolver", observation=""
    )
    assert response.status_code == 422
    assert set(response.json()["detail"]["fields"]) == {"observation"}
    assert state(db_engine, t_a) == ("Pendiente de revisión", 2)


def test_cp_19_04_return_keeps_progress_and_reason(
    db_engine: Engine, world: dict[str, Any]
) -> None:
    t_a = assign(db_engine, world, "F1", "A1")
    act(db_engine, world, "A1", t_a, "progress", 1, note="Primer avance")
    act(db_engine, world, "A1", t_a, "completion-report", 2)
    returned = act(
        db_engine,
        world,
        "F1",
        t_a,
        "review",
        3,
        decision="devolver",
        observation="Completar resumen",
    )
    assert returned.status_code == 200, returned.text
    assert returned.json()["status"] == "En curso"
    detail = ApiAs(db_engine, world["A1"]).get(f"/api/tasks/{t_a['id']}").json()
    assert detail["status_changes"][-1]["observation"] == "Completar resumen"
    assert [p["note"] for p in detail["progress"]] == ["Primer avance"]
    assert v25_state(db_engine, world) == "Editable"
    with db_engine.connect() as connection:
        reason = connection.execute(
            text(
                "SELECT reason FROM audit_event WHERE action = 'task.returned' "
                "AND object_id = :id"
            ),
            {"id": t_a["id"]},
        ).scalar_one()
    assert reason == "Completar resumen"


def test_cp_19_05_own_task_closed_without_a_peer(
    db_engine: Engine, world: dict[str, Any]
) -> None:
    t_f = assign(db_engine, world, "F1", "F1")
    closed = act(db_engine, world, "F1", t_f, "close", 1)
    assert closed.status_code == 200, closed.text
    assert closed.json()["status"] == "Completada"
    detail = ApiAs(db_engine, world["F1"]).get(f"/api/tasks/{t_f['id']}").json()
    assert detail["status_changes"][-1]["actor_id"] == str(world["F1"])
    assert v25_state(db_engine, world) == "Editable"


def test_direccion_does_not_review_practicante_work(
    db_engine: Engine, world: dict[str, Any]
) -> None:
    t_a = assign(db_engine, world, "D1", "A1")
    act(db_engine, world, "A1", t_a, "completion-report", 1)
    assert (
        act(db_engine, world, "D1", t_a, "review", 2, decision="aprobar").status_code
        == 403
    )
    assert state(db_engine, t_a) == ("Pendiente de revisión", 2)


def test_concurrent_reviews_decide_once(
    db_engine: Engine, world: dict[str, Any]
) -> None:
    """Two reviewers on the same revision: one wins, the other gets a conflict."""
    t_a = assign(db_engine, world, "F1", "A1")
    act(db_engine, world, "A1", t_a, "completion-report", 1)
    first = act(db_engine, world, "F1", t_a, "review", 2, decision="aprobar")
    second = act(
        db_engine,
        world,
        "F2",
        t_a,
        "review",
        2,
        decision="devolver",
        observation="Tarde",
    )
    assert (first.status_code, second.status_code) == (200, 409)
    assert state(db_engine, t_a) == ("Completada", 3)
    assert (
        count(db_engine, "audit_event", "action IN ('task.closed', 'task.returned')")
        == 1
    )


def test_suspended_task_cannot_be_reviewed_or_closed(
    db_engine: Engine, world: dict[str, Any]
) -> None:
    from app.tasks.repository import suspend_open_tasks

    t_a = assign(db_engine, world, "F1", "A1")
    act(db_engine, world, "A1", t_a, "completion-report", 1)
    t_f = assign(db_engine, world, "D1", "F2")
    with db_engine.begin() as connection:
        suspend_open_tasks(connection, world["A1"], world["D1"])
        suspend_open_tasks(connection, world["F2"], world["D1"])
    assert (
        act(db_engine, world, "F1", t_a, "review", 3, decision="aprobar").status_code
        == 409
    )
    assert act(db_engine, world, "F2", t_f, "close", 2).status_code == 409
    assert state(db_engine, t_a)[0] == state(db_engine, t_f)[0] == "Suspendida"
