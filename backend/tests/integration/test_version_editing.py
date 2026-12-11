"""CU-08 with real PostgreSQL. CP-08-01..06 (SRS pp. 62-63), Annex C @CT01.

Drives the real HTTP application with the persisted-account fixture; the
browser boundary is covered by ``test_authenticated_version_editing``.
"""

import threading
from typing import Any
from uuid import UUID, uuid4

import pytest
from httpx import Response
from sqlalchemy import Engine, text
from sqlalchemy.exc import DBAPIError, IntegrityError

from tests.support.api import ApiAs
from tests.support.database import audit_actions, count, seed_sessions
from tests.support.tasks import task_body


@pytest.fixture
def world(db_engine: Engine, accounts: dict[str, UUID]) -> dict[str, UUID]:
    """F-D, F-S, F-R: RB (low) with V25 and RA (high) with its 2025 version."""
    ids = dict(accounts)
    ids.update(seed_sessions(db_engine, accounts["D1"]))
    for label, name, sensitivity in (
        ("RB", "Ensayo Agua", "baja"),
        ("RA", "Ensayo Cooperación", "alta"),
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
        ids[f"V{label}"] = UUID(body["versions"][0]["id"])
    ids["V25"] = ids["VRB"]
    return ids


def assign(
    engine: Engine, world: dict[str, UUID], who: str, version: str = "V25"
) -> str:
    """Dirección assigns the version (T-F, T-P or T-D style task, F-T p. 53)."""
    response = ApiAs(engine, world["D1"]).post(
        "/api/tasks", json=task_body(world[who], "version", str(world[version]))
    )
    assert response.status_code == 201, response.text
    return response.json()["id"]


def body(expected: int = 1, key: str | None = None, **content: Any) -> dict[str, Any]:
    tags = content.pop("tag_ids", [])
    return {
        "operation_key": key or str(uuid4()),
        "expected_revision": expected,
        "content": content or {"resumen": "Resumen corregido de ensayo"},
        "tag_ids": tags,
    }


def put(
    engine: Engine, account: UUID, version: UUID, payload: dict[str, Any]
) -> Response:
    return ApiAs(engine, account).put(f"/api/versions/{version}/content", json=payload)


def test_cp_08_01_saves_new_revision_with_author_and_keeps_r1(
    db_engine: Engine, world: dict[str, UUID]
) -> None:
    assign(db_engine, world, "F1")
    as_f1 = ApiAs(db_engine, world["F1"])
    opened = as_f1.get(f"/api/versions/{world['V25']}")
    assert opened.status_code == 200, opened.text
    assert (opened.json()["revision"], opened.json()["editable_by_me"]) == (1, True)

    saved = put(db_engine, world["F1"], world["V25"], body())
    assert saved.status_code == 200, saved.text
    detail = as_f1.get(f"/api/versions/{world['V25']}").json()
    assert detail["revision"] == 2
    assert detail["content"]["resumen"] == "Resumen corregido de ensayo"
    assert detail["author_identifier"] == "F1"
    assert detail["work_state"] == "Editable"
    assert [(h["number"], h["author_identifier"]) for h in detail["history"]] == [
        (1, "D1"),
        (2, "F1"),
    ]
    first = as_f1.get(f"/api/versions/{world['V25']}/revisions/1")
    assert first.status_code == 200
    assert first.json()["content"] == {}
    assert audit_actions(db_engine, "version") == ["version.revision_saved"]


def test_cp_08_02_ct_01_second_save_on_r1_is_a_conflict(
    db_engine: Engine, world: dict[str, UUID]
) -> None:
    """Annex C @CU08 @CT01: Uno/r2 persists and Dos does not overwrite it."""
    assign(db_engine, world, "F1")
    assign(db_engine, world, "F2")
    assert (
        put(db_engine, world["F1"], world["V25"], body(resumen="Uno")).status_code
        == 200
    )
    stale = put(db_engine, world["F2"], world["V25"], body(resumen="Dos"))
    assert stale.status_code == 409
    current = ApiAs(db_engine, world["F2"]).get(f"/api/versions/{world['V25']}").json()
    assert (current["revision"], current["content"]["resumen"]) == (2, "Uno")
    assert audit_actions(db_engine, "version") == ["version.revision_saved"]


def wait_for_lock_waiter(engine: Engine) -> bool:
    import time

    deadline = time.monotonic() + 5
    while time.monotonic() < deadline:
        with engine.connect() as connection:
            if connection.execute(
                text(
                    "SELECT count(*) FROM pg_stat_activity "
                    "WHERE wait_event_type = 'Lock' AND datname = current_database()"
                )
            ).scalar_one():
                return True
        time.sleep(0.05)
    return False


def test_ct_01_concurrent_save_waits_and_rechecks_the_revision(
    db_engine: Engine, world: dict[str, UUID]
) -> None:
    """A save blocked behind another writer sees its revision once it commits."""
    assign(db_engine, world, "F2")
    results: list[Response] = []
    with db_engine.begin() as other:
        other.execute(
            text("SELECT 1 FROM resolution_version WHERE id = :id FOR UPDATE"),
            {"id": world["V25"]},
        )
        other.execute(
            text(
                "INSERT INTO version_revision (version_id, number, content, author_id) "
                'VALUES (:id, 2, \'{"resumen": "Uno"}\', :author)'
            ),
            {"id": world["V25"], "author": world["D1"]},
        )
        worker = threading.Thread(
            target=lambda: results.append(
                put(db_engine, world["F2"], world["V25"], body(resumen="Dos"))
            )
        )
        worker.start()
        assert wait_for_lock_waiter(db_engine)
    worker.join(10)
    assert results[0].status_code == 409
    assert count(db_engine, "version_revision", "version_id = :v", v=world["V25"]) == 2


def test_two_simultaneous_saves_decide_once(
    db_engine: Engine, world: dict[str, UUID]
) -> None:
    assign(db_engine, world, "F1")
    assign(db_engine, world, "F2")
    results: list[int] = []
    workers = [
        threading.Thread(
            target=lambda who=who: results.append(
                put(db_engine, world[who], world["V25"], body(resumen=who)).status_code
            )
        )
        for who in ("F1", "F2")
    ]
    for worker in workers:
        worker.start()
    for worker in workers:
        worker.join(10)
    assert sorted(results) == [200, 409]
    assert count(db_engine, "version_revision", "version_id = :v", v=world["V25"]) == 2


def test_cp_08_03_without_active_task_nothing_changes(
    db_engine: Engine, world: dict[str, UUID]
) -> None:
    denied = put(db_engine, world["F1"], world["V25"], body())
    assert denied.status_code == 403
    assert "tarea activa" in denied.json()["detail"]["message"]
    assert count(db_engine, "version_revision", "version_id = :v", v=world["V25"]) == 1
    assert audit_actions(db_engine, "version") == []


def test_closed_task_no_longer_enables_editing(
    db_engine: Engine, world: dict[str, UUID]
) -> None:
    task_id = assign(db_engine, world, "F1")
    closed = ApiAs(db_engine, world["F1"]).post(
        f"/api/tasks/{task_id}/close", json={"expected_revision": 1}
    )
    assert closed.status_code == 200
    assert put(db_engine, world["F1"], world["V25"], body()).status_code == 403


@pytest.mark.parametrize(
    "statement",
    [
        "UPDATE resolution_version SET work_state = 'Pendiente de Validación' WHERE id = :v",
        "UPDATE resolution_version SET work_state = 'Certificada' WHERE id = :v",
        "UPDATE resolution SET lifecycle = 'Inactiva' WHERE id = :r",
        "UPDATE resolution SET locked = true WHERE id = :r",
    ],
)
def test_non_editable_or_blocked_version_rejects_saving(
    db_engine: Engine, world: dict[str, UUID], statement: str
) -> None:
    assign(db_engine, world, "F1")
    with db_engine.begin() as connection:
        connection.execute(text(statement), {"v": world["V25"], "r": world["RB"]})
    assert put(db_engine, world["F1"], world["V25"], body()).status_code == 409
    assert count(db_engine, "version_revision", "version_id = :v", v=world["V25"]) == 1


def test_cp_08_04_direccion_creates_tag_available_for_selection(
    db_engine: Engine, world: dict[str, UUID]
) -> None:
    created = ApiAs(db_engine, world["D1"]).post("/api/tags", json={"name": "Salud"})
    assert created.status_code == 201, created.text
    listed = ApiAs(db_engine, world["F1"]).get("/api/tags").json()
    assert [tag["name"] for tag in listed] == ["Salud"]
    duplicate = ApiAs(db_engine, world["D1"]).post("/api/tags", json={"name": "SALUD"})
    assert duplicate.status_code == 409
    assert audit_actions(db_engine, "tag") == ["tag.created"]


def test_cp_08_05_applies_existing_tag_to_the_working_revision(
    db_engine: Engine, world: dict[str, UUID]
) -> None:
    agua = ApiAs(db_engine, world["D1"]).post("/api/tags", json={"name": "Agua"}).json()
    assign(db_engine, world, "F1")
    saved = put(
        db_engine,
        world["F1"],
        world["V25"],
        body(tag_ids=[agua["id"]], resumen="Con etiqueta"),
    )
    assert saved.status_code == 200, saved.text
    assert [tag["name"] for tag in saved.json()["tags"]] == ["Agua"]
    first = ApiAs(db_engine, world["F1"]).get(
        f"/api/versions/{world['V25']}/revisions/1"
    )
    assert first.json()["tags"] == []


def test_cp_08_06_funcionario_cannot_add_to_the_catalog(
    db_engine: Engine, world: dict[str, UUID]
) -> None:
    denied = ApiAs(db_engine, world["F1"]).post("/api/tags", json={"name": "Salud"})
    assert denied.status_code == 403
    assert count(db_engine, "tag") == 0


def test_f1_invalid_fields_keep_the_revision(
    db_engine: Engine, world: dict[str, UUID]
) -> None:
    assign(db_engine, world, "F1")
    invalid = put(
        db_engine,
        world["F1"],
        world["V25"],
        body(adopcion="Votación", voto="No aplica", estado="cerrada"),
    )
    assert invalid.status_code == 422
    assert set(invalid.json()["detail"]["fields"]) == {"voto_motivo", "estado"}
    unknown_tag = put(
        db_engine, world["F1"], world["V25"], body(tag_ids=[str(uuid4())])
    )
    assert unknown_tag.status_code == 422
    assert "tag_ids" in unknown_tag.json()["detail"]["fields"]
    assert count(db_engine, "version_revision", "version_id = :v", v=world["V25"]) == 1


def test_rn_07_consensus_withdraws_the_vote_and_history_keeps_it(
    db_engine: Engine, world: dict[str, UUID]
) -> None:
    """CT-07: the vote is no longer applicable; the earlier revision keeps it."""
    assign(db_engine, world, "F1")
    votacion = body(adopcion="Votación", voto="A favor")
    assert put(db_engine, world["F1"], world["V25"], votacion).status_code == 200
    consenso = put(
        db_engine,
        world["F1"],
        world["V25"],
        body(2, adopcion="Consenso", voto="A favor"),
    )
    assert consenso.json()["content"]["voto"] is None
    r2 = ApiAs(db_engine, world["F1"]).get(f"/api/versions/{world['V25']}/revisions/2")
    assert r2.json()["content"]["voto"] == "A favor"


def test_f3_retry_with_same_key_does_not_duplicate(
    db_engine: Engine, world: dict[str, UUID]
) -> None:
    assign(db_engine, world, "F1")
    payload = body()
    first = put(db_engine, world["F1"], world["V25"], payload)
    again = put(db_engine, world["F1"], world["V25"], payload)
    assert (first.status_code, again.status_code) == (200, 200)
    assert again.json()["revision"] == 2
    assert count(db_engine, "version_revision", "version_id = :v", v=world["V25"]) == 2
    assert audit_actions(db_engine, "version") == ["version.revision_saved"]


def test_consultation_scope_and_practicante_assignment(
    db_engine: Engine, world: dict[str, UUID]
) -> None:
    as_p1 = ApiAs(db_engine, world["P1"])
    assert as_p1.get(f"/api/versions/{world['V25']}").status_code == 404
    assign(db_engine, world, "P1")
    assert as_p1.get(f"/api/versions/{world['V25']}").status_code == 200
    assert put(db_engine, world["P1"], world["V25"], body()).status_code == 200
    as_a1 = ApiAs(db_engine, world["A1"])
    assert as_a1.get(f"/api/versions/{world['VRA']}").status_code == 404
    assert put(db_engine, world["A1"], world["VRA"], body()).status_code == 404
    assert as_a1.get(f"/api/versions/{uuid4()}").status_code == 404


def test_failed_audit_rolls_back_the_revision(
    db_engine: Engine, world: dict[str, UUID], monkeypatch: pytest.MonkeyPatch
) -> None:
    from app.versions import repository

    def broken(*_: object) -> None:
        raise RuntimeError("forced audit failure")

    assign(db_engine, world, "F1")
    monkeypatch.setattr(repository, "write_audit", broken)
    with pytest.raises(RuntimeError):
        put(db_engine, world["F1"], world["V25"], body())
    assert count(db_engine, "version_revision", "version_id = :v", v=world["V25"]) == 1


def test_database_keeps_revisions_and_tags_immutable(
    db_engine: Engine, world: dict[str, UUID]
) -> None:
    with pytest.raises(DBAPIError), db_engine.begin() as connection:
        connection.execute(
            text(
                'UPDATE version_revision SET content = \'{"resumen": "x"}\' WHERE version_id = :v'
            ),
            {"v": world["V25"]},
        )
    with pytest.raises(DBAPIError), db_engine.begin() as connection:
        connection.execute(
            text("DELETE FROM version_revision WHERE version_id = :v"),
            {"v": world["V25"]},
        )
    with pytest.raises(IntegrityError), db_engine.begin() as connection:
        connection.execute(
            text("INSERT INTO version_revision_tag VALUES (:v, 1, gen_random_uuid())"),
            {"v": world["V25"]},
        )
    with pytest.raises(IntegrityError), db_engine.begin() as connection:
        for name in ("Agua", "agua"):
            connection.execute(
                text("INSERT INTO tag (name, created_by) VALUES (:n, :a)"),
                {"n": name, "a": world["D1"]},
            )


def test_cp_02_04_suspended_task_denies_saving(
    db_engine: Engine, world: dict[str, UUID]
) -> None:
    """RF-02.3 task side: after the deactivation hook, no save is accepted.

    The account stays active here so the denial comes from the suspended task,
    not from authentication; F01 must call the hook inside deactivation.
    """
    from app.tasks.repository import suspend_open_tasks

    assign(db_engine, world, "F1")
    with db_engine.begin() as connection:
        connection.execute(
            text("SELECT 1 FROM account WHERE id = :id FOR UPDATE"), {"id": world["F1"]}
        )
        assert len(suspend_open_tasks(connection, world["F1"], world["D1"])) == 1
    assert put(db_engine, world["F1"], world["V25"], body()).status_code == 403
    assert count(db_engine, "version_revision", "version_id = :v", v=world["V25"]) == 1
