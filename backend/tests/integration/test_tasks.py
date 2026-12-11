"""CU-18 with real PostgreSQL. CP-18-01..04 (SRS pp. 73-74); RF-02.3 hook.

Drives the real HTTP application; only the authenticated account id is
injected until F01 integrates login (see ``tests/support/api.py``).
"""

import threading
import time
from typing import Any
from uuid import UUID, uuid4

import pytest
from httpx import Response
from sqlalchemy import Engine, text
from sqlalchemy.exc import IntegrityError

from tests.support.api import ApiAs
from tests.support.database import audit_actions, count, seed_sessions


@pytest.fixture
def world(db_engine: Engine, accounts: dict[str, UUID]) -> dict[str, UUID]:
    """F-D accounts, F-S sessions and F-R/F-V: RB (low) with V25, RM (medium)."""
    ids = dict(accounts)
    ids.update(seed_sessions(db_engine, accounts["D1"]))
    for label, name, sensitivity in (
        ("RB", "Ensayo Agua", "baja"),
        ("RM", "Ensayo Educación", "media"),
    ):
        response = ApiAs(db_engine, accounts["D1"]).post(
            "/api/resolutions",
            json={
                "operation_key": str(uuid4()),
                "name": name,
                "item": "III",
                "context": "Seguimiento académico",
                "reference": f"SIM/REF/{label}",
                "sensitivity": sensitivity,
                "year": 2025,
                "session_id": str(ids["S25"]),
            },
        )
        assert response.status_code == 201, response.text
        body = response.json()
        ids[label] = UUID(body["id"])
        if label == "RB":
            ids["V25"] = UUID(body["versions"][0]["id"])
    return ids


def wait_for_lock_waiter(engine: Engine, timeout: float = 5.0) -> bool:
    """Observe a backend blocked on a row lock instead of sleeping blindly."""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        with engine.connect() as connection:
            waiting = connection.execute(
                text(
                    "SELECT count(*) FROM pg_stat_activity "
                    "WHERE wait_event_type = 'Lock' AND datname = current_database()"
                )
            ).scalar_one()
        if waiting:
            return True
        time.sleep(0.05)
    return False


def f_t(world: dict[str, UUID], assignee: str, **changes: Any) -> dict[str, Any]:
    body: dict[str, Any] = {
        "operation_key": str(uuid4()),
        "title": "Completar ficha",
        "description": "Revisar campos del período",
        "priority": "alta",
        "assignee_id": str(world[assignee]),
        "object_type": "version",
        "object_id": str(world["V25"]),
    }
    body.update(changes)
    return body


def create(engine: Engine, world: dict[str, UUID], who: str, body: dict) -> Response:
    return ApiAs(engine, world[who]).post("/api/tasks", json=body)


def test_cp_18_01_assign_follow_and_trace(
    db_engine: Engine, world: dict[str, UUID]
) -> None:
    missing = create(db_engine, world, "F1", f_t(world, "A1", title=""))
    assert missing.status_code == 422
    assert set(missing.json()["detail"]["fields"]) == {"title"}
    assert count(db_engine, "task") == 0

    created = create(db_engine, world, "F1", f_t(world, "A1"))
    assert created.status_code == 201, created.text
    task = created.json()
    assert (task["status"], task["due_date"], task["revision"]) == ("En curso", None, 1)
    assert (task["assignee_id"], task["object_type"], task["object_id"]) == (
        str(world["A1"]),
        "version",
        str(world["V25"]),
    )

    progress = ApiAs(db_engine, world["A1"]).post(
        f"/api/tasks/{task['id']}/progress",
        json={"expected_revision": 1, "note": "Resumen completado"},
    )
    assert progress.status_code == 200, progress.text
    assert progress.json()["revision"] == 2

    detail = ApiAs(db_engine, world["F1"]).get(f"/api/tasks/{task['id']}")
    assert detail.status_code == 200
    body = detail.json()
    assert [(a["assignee_id"], a["assigned_by"]) for a in body["assignments"]] == [
        (str(world["A1"]), str(world["F1"]))
    ]
    assert [(c["from_status"], c["to_status"]) for c in body["status_changes"]] == [
        (None, "En curso")
    ]
    assert [(p["note"], p["author_id"]) for p in body["progress"]] == [
        ("Resumen completado", str(world["A1"]))
    ]
    assert audit_actions(db_engine, "task") == [
        "task.created",
        "task.progress_reported",
    ]


@pytest.mark.parametrize(
    ("who", "assignee", "case"),
    [("F1", "F2", "CP-18-02"), ("A1", "A1", "CP-18-03"), ("P1", "P1", "CP-18-03")],
)
def test_denied_assignments_create_nothing(
    db_engine: Engine, world: dict[str, UUID], who: str, assignee: str, case: str
) -> None:
    response = create(db_engine, world, who, f_t(world, assignee))
    assert response.status_code == 403, case
    assert count(db_engine, "task") == 0
    assert count(db_engine, "task_assignment") == 0
    assert audit_actions(db_engine, "task") == []


def test_cp_18_04_self_assignment_is_recorded(
    db_engine: Engine, world: dict[str, UUID]
) -> None:
    response = create(db_engine, world, "F1", f_t(world, "F1"))
    assert response.status_code == 201
    assert (
        count(
            db_engine,
            "task_assignment",
            "assignee_id = :f1 AND assigned_by = :f1",
            f1=world["F1"],
        )
        == 1
    )


def test_incompatible_or_inactive_responsible_is_rejected(
    db_engine: Engine, world: dict[str, UUID]
) -> None:
    medium = create(
        db_engine,
        world,
        "D1",
        f_t(world, "P1", object_type="resolution", object_id=str(world["RM"])),
    )
    inactive = create(db_engine, world, "D1", f_t(world, "X1"))
    for response in (medium, inactive):
        assert response.status_code == 422
        assert set(response.json()["detail"]["fields"]) == {"assignee_id"}
    assert count(db_engine, "task") == 0


def test_session_and_resolution_objects(
    db_engine: Engine, world: dict[str, UUID]
) -> None:
    for object_type, label in (("session", "S26"), ("resolution", "RB")):
        response = create(
            db_engine,
            world,
            "D1",
            f_t(world, "F2", object_type=object_type, object_id=str(world[label])),
        )
        assert response.status_code == 201, response.text
    wrong = create(
        db_engine,
        world,
        "D1",
        f_t(world, "F2", object_type="session", object_id=str(world["RB"])),
    )
    assert wrong.status_code == 422
    assert set(wrong.json()["detail"]["fields"]) == {"object_id"}


def test_blocked_resolution_accepts_no_task(
    db_engine: Engine, world: dict[str, UUID]
) -> None:
    with db_engine.begin() as connection:
        connection.execute(
            text("UPDATE resolution SET locked = true WHERE id = :id"),
            {"id": world["RB"]},
        )
    response = create(db_engine, world, "D1", f_t(world, "A1"))
    assert response.status_code == 409
    assert count(db_engine, "task") == 0


def test_retry_with_the_same_key_does_not_duplicate(
    db_engine: Engine, world: dict[str, UUID]
) -> None:
    body = f_t(world, "A1")
    first = create(db_engine, world, "F1", body)
    again = create(db_engine, world, "F1", body)
    assert (first.status_code, again.status_code) == (201, 200)
    assert first.json()["id"] == again.json()["id"]
    assert count(db_engine, "task") == 1
    assert audit_actions(db_engine, "task") == ["task.created"]


def test_listing_is_filtered_by_the_server(
    db_engine: Engine, world: dict[str, UUID]
) -> None:
    of_a1 = create(db_engine, world, "F1", f_t(world, "A1")).json()["id"]
    of_f1 = create(db_engine, world, "F1", f_t(world, "F1")).json()["id"]

    def listed(who: str) -> set[str]:
        response = ApiAs(db_engine, world[who]).get("/api/tasks")
        assert response.status_code == 200
        return {task["id"] for task in response.json()}

    assert listed("D1") == {of_a1, of_f1}
    assert listed("F2") == {of_a1}
    assert listed("A1") == {of_a1}
    assert listed("P1") == set()
    assert ApiAs(db_engine, world["P1"]).get(f"/api/tasks/{of_a1}").status_code == 404


def test_stale_progress_is_a_conflict_without_overwrite(
    db_engine: Engine, world: dict[str, UUID]
) -> None:
    task_id = create(db_engine, world, "F1", f_t(world, "A1")).json()["id"]
    url = f"/api/tasks/{task_id}/progress"
    first = ApiAs(db_engine, world["A1"]).post(
        url, json={"expected_revision": 1, "note": "Uno"}
    )
    stale = ApiAs(db_engine, world["A1"]).post(
        url, json={"expected_revision": 1, "note": "Dos"}
    )
    assert (first.status_code, stale.status_code) == (200, 409)
    assert count(db_engine, "task_progress") == 1


def test_failed_audit_rolls_back_the_assignment(
    db_engine: Engine, world: dict[str, UUID], monkeypatch: pytest.MonkeyPatch
) -> None:
    from app.tasks import repository

    def broken(*_: object) -> None:
        raise RuntimeError("forced audit failure")

    monkeypatch.setattr(repository, "write_audit", broken)
    with pytest.raises(RuntimeError):
        create(db_engine, world, "F1", f_t(world, "A1"))
    assert count(db_engine, "task") == 0
    assert count(db_engine, "task_assignment") == 0


def test_database_enforces_one_typed_object_and_return_reason(
    db_engine: Engine, world: dict[str, UUID]
) -> None:
    with pytest.raises(IntegrityError), db_engine.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO task (operation_key, title, description, priority, "
                "assignee_id, object_type, version_id, resolution_id, created_by) "
                "VALUES (gen_random_uuid(), 't', 'd', 'alta', :a, 'version', :v, :r, :a)"
            ),
            {"a": world["A1"], "v": world["V25"], "r": world["RB"]},
        )
    task_id = create(db_engine, world, "F1", f_t(world, "A1")).json()["id"]
    with pytest.raises(IntegrityError), db_engine.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO task_status_change (task_id, from_status, to_status, actor_id) "
                "VALUES (:t, 'Pendiente de revisión', 'En curso', :f)"
            ),
            {"t": task_id, "f": world["F1"]},
        )


def test_assignment_waits_for_concurrent_deactivation_and_is_rejected(
    db_engine: Engine, world: dict[str, UUID]
) -> None:
    """ADR 007 lock order: deactivation holds the account FOR UPDATE; the
    assignment waits on FOR SHARE and then sees the inactive responsible."""
    result: dict[str, Response] = {}
    with db_engine.connect() as blocker:
        transaction = blocker.begin()
        blocker.execute(
            text("SELECT id FROM account WHERE id = :id FOR UPDATE"),
            {"id": world["A1"]},
        )
        blocker.execute(
            text("UPDATE account SET active = false WHERE id = :id"),
            {"id": world["A1"]},
        )
        worker = threading.Thread(
            target=lambda: result.update(
                response=create(db_engine, world, "F1", f_t(world, "A1"))
            )
        )
        worker.start()
        assert wait_for_lock_waiter(db_engine), "the assignment must wait for the lock"
        assert worker.is_alive()
        transaction.commit()
        worker.join(timeout=10)
    assert result["response"].status_code == 422
    assert count(db_engine, "task") == 0


def test_rf_02_3_suspension_hook_keeps_responsible_and_progress(
    db_engine: Engine, world: dict[str, UUID]
) -> None:
    """Partial CP-02-04: the task side of deactivation. F01 calls the hook in
    its own deactivation transaction; account revocation is F01's."""
    from app.tasks.repository import suspend_open_tasks

    task_id = create(db_engine, world, "F1", f_t(world, "A1")).json()["id"]
    ApiAs(db_engine, world["A1"]).post(
        f"/api/tasks/{task_id}/progress",
        json={"expected_revision": 1, "note": "Avance"},
    )
    closed_elsewhere = create(db_engine, world, "F1", f_t(world, "F1")).json()["id"]
    with db_engine.begin() as connection:
        suspended = suspend_open_tasks(connection, world["A1"], world["D1"])
        connection.execute(
            text("UPDATE account SET active = false WHERE id = :id"),
            {"id": world["A1"]},
        )
    assert suspended == [UUID(task_id)]
    with db_engine.connect() as connection:
        row = connection.execute(
            text("SELECT status, assignee_id FROM task WHERE id = :id"), {"id": task_id}
        ).one()
        other = connection.execute(
            text("SELECT status FROM task WHERE id = :id"), {"id": closed_elsewhere}
        ).scalar_one()
    assert (row.status, row.assignee_id, other) == (
        "Suspendida",
        world["A1"],
        "En curso",
    )
    assert count(db_engine, "task_progress", "task_id = :t", t=task_id) == 1
    assert audit_actions(db_engine, "task")[-1] == "task.suspended"
    denied = ApiAs(db_engine, world["A1"]).post(
        f"/api/tasks/{task_id}/progress", json={"expected_revision": 3, "note": "Tarde"}
    )
    assert denied.status_code == 401


def test_rf_18_1_candidates_and_responsible_identifier(
    db_engine: Engine, world: dict[str, UUID]
) -> None:
    """The assignment form offers only accounts the actor may assign."""
    offered = ApiAs(db_engine, world["F1"]).get("/api/tasks/candidates")
    assert offered.status_code == 200
    assert sorted((a["identifier"], a["role"]) for a in offered.json()) == [
        ("A1", "ACADE"),
        ("F1", "Funcionario"),
        ("P1", "Pregrado"),
    ]
    everyone = ApiAs(db_engine, world["D1"]).get("/api/tasks/candidates").json()
    assert {a["identifier"] for a in everyone} == {"D1", "D2", "F1", "F2", "A1", "P1"}
    assert all("password" not in key for a in everyone for key in a)
    assert ApiAs(db_engine, world["A1"]).get("/api/tasks/candidates").status_code == 403
    task = create(db_engine, world, "F1", f_t(world, "A1")).json()
    assert task["assignee_identifier"] == "A1"
