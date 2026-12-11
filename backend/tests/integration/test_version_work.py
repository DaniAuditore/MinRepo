from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy import text

from app.main import app
from tests.identity_support import MUTATION, ORIGIN, browser, identity_db, login
from tests.integration.test_tasks import task_context

__all__ = ["browser", "identity_db", "task_context"]


def work_path(assignment):
    return f"/api/versions/{assignment['version_id']}/work"


def grant(browser, assignment, assignee):
    result = browser.post(
        "/api/tasks",
        headers=MUTATION,
        json={
            **assignment,
            "operation_key": str(uuid4()),
            "assignee_id": assignee,
            **(
                {"supervisor_id": None} if assignee != assignment["assignee_id"] else {}
            ),
        },
    )
    assert result.status_code == 201
    return result.json()["id"]


def save(client, path, number, **changes):
    return client.put(
        path, headers=MUTATION, json={"expected_revision": number, "changes": changes}
    )


def test_task_required_even_for_direction_and_deactivation_denies_save(
    identity_db, browser, task_context
):
    accounts, _, assignment = task_context
    path = work_path(assignment)
    assert save(browser, path, 1, summary="Dirección sin tarea").status_code == 403
    task_id = grant(
        browser, {**assignment, "supervisor_id": accounts["F1"]}, accounts["A1"]
    )
    with TestClient(app, base_url=ORIGIN) as intern:
        assert login(intern, "A1").status_code == 200
        assert intern.get(path).json()["number"] == 1
        assert save(intern, path, 1, summary="Avance previo").status_code == 200
        assert (
            browser.post(
                f"/api/accounts/{accounts['A1']}/deactivate", headers=MUTATION
            ).status_code
            == 200
        )
        assert save(intern, path, 2, summary="Cambio no autorizado").status_code == 401
    assert browser.get(f"/api/tasks/{task_id}").json()["task"]["state"] == "Suspendida"
    with identity_db.connect() as db:
        rows = db.execute(
            text("""SELECT number, content, author_id::text FROM version_revision
            WHERE version_id = :id ORDER BY number"""),
            {"id": assignment["version_id"]},
        ).all()
        assert len(rows) == 2
        assert (
            rows[1].content["summary"] == "Avance previo"
            and rows[1].author_id == accounts["A1"]
        )


def test_tag_permissions_and_previous_snapshot(identity_db, browser, task_context):
    accounts, _, assignment = task_context
    path = work_path(assignment)
    tag = browser.post("/api/tags", headers=MUTATION, json={"name": "Agua"})
    assert tag.status_code == 201
    tag_id = tag.json()["id"]
    assert browser.get("/api/tags").json() == [tag.json()]
    grant(browser, assignment, accounts["F1"])
    snapshot = {"summary": "Certificado sintético anterior", "tags": []}
    with identity_db.begin() as db:
        # Synthetic prior snapshot; does not simulate a working certification operation.
        db.execute(
            text("""UPDATE version_revision SET content = CAST(:content AS jsonb)
            WHERE version_id = :id AND number = 1"""),
            {
                "id": assignment["version_id"],
                "content": '{"summary":"Certificado sintético anterior","tags":[]}',
            },
        )
    with TestClient(app, base_url=ORIGIN) as staff:
        assert login(staff, "F1").status_code == 200
        assert (
            staff.post(
                "/api/tags", headers=MUTATION, json={"name": "Salud"}
            ).status_code
            == 403
        )
        assert save(staff, path, 1, tag_ids=[str(uuid4())]).status_code == 422
        result = save(staff, path, 1, tag_ids=[tag_id], summary="Borrador nuevo")
        assert result.status_code == 200
        assert result.json()["content"]["tags"] == [tag.json()]
    with identity_db.connect() as db:
        rows = (
            db.execute(
                text(
                    "SELECT content FROM version_revision WHERE version_id = :id ORDER BY number"
                ),
                {"id": assignment["version_id"]},
            )
            .scalars()
            .all()
        )
        assert rows[0] == snapshot
        assert rows[1]["summary"] == "Borrador nuevo"


def test_parallel_saves_allow_only_one_revision(identity_db, browser, task_context):
    accounts, _, assignment = task_context
    for who in ("F1", "F2"):
        grant(browser, assignment, accounts[who])
    path = work_path(assignment)
    barrier = Barrier(2, timeout=8)

    def edit(who):
        with TestClient(app, base_url=ORIGIN) as staff:
            assert login(staff, who).status_code == 200
            assert staff.get(path).json()["number"] == 1
            barrier.wait()
            return save(staff, path, 1, summary=who)

    with ThreadPoolExecutor(max_workers=2) as pool:
        responses = list(pool.map(edit, ("F1", "F2")))
    assert sorted(response.status_code for response in responses) == [200, 409]
    accepted = next(
        response.json() for response in responses if response.status_code == 200
    )
    assert accepted["number"] == 2
    with identity_db.connect() as db:
        assert (
            db.execute(
                text("""SELECT content->>'summary' FROM version_revision
            WHERE version_id=:id AND number=2"""),
                {"id": assignment["version_id"]},
            ).scalar_one()
            == accepted["content"]["summary"]
        )
