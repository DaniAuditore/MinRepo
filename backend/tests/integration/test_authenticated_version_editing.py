"""CU-08 through F01's real browser boundary (ADR 007).

No dependency is replaced: accounts log in with a session cookie, mutations
carry the exact Origin and the non-simple header. Added after the CU-08 GREEN
commit to verify CP-08-01/02/04/06 end to end; it is not a TDD cycle.
"""

from uuid import uuid4

from fastapi.testclient import TestClient

from app.main import app
from tests.identity_support import (
    MUTATION,
    ORIGIN,
    bootstrap,
    browser,
    create_account,
    identity_db,
    login,
)
from tests.support.database import audit_actions, count, seed_sessions

__all__ = ["browser", "identity_db"]


def _save(client: TestClient, v25: str, expected: int, summary: str, **extra) -> int:
    return client.put(
        f"/api/versions/{v25}/content",
        json={
            "operation_key": str(uuid4()),
            "expected_revision": expected,
            "content": {"resumen": summary},
            "tag_ids": extra.get("tag_ids", []),
        },
        headers=extra.get("headers", MUTATION),
    ).status_code


def test_authenticated_editing_with_tags_and_conflict(identity_db, browser):
    director = bootstrap(identity_db)
    sessions = seed_sessions(identity_db, director.id)
    assert login(browser, "D1").status_code == 200
    accounts = {
        name: create_account(browser, name, "Funcionario").json()["id"]
        for name in ("F1", "F2")
    }
    created = browser.post(
        "/api/resolutions",
        json={
            "operation_key": str(uuid4()),
            "name": "Ensayo Agua",
            "item": "III",
            "context": "Seguimiento académico del agua",
            "reference": "SIM/REF/RB",
            "sensitivity": "baja",
            "year": 2025,
            "session_id": str(sessions["S25"]),
        },
        headers=MUTATION,
    )
    v25 = created.json()["versions"][0]["id"]
    agua = browser.post("/api/tags", json={"name": "Agua"}, headers=MUTATION)
    assert agua.status_code == 201, "CP-08-04"
    for name in ("F1", "F2"):
        task = browser.post(
            "/api/tasks",
            json={
                "operation_key": str(uuid4()),
                "title": "Completar ficha",
                "description": "Revisar campos del período",
                "priority": "alta",
                "assignee_id": accounts[name],
                "object_type": "version",
                "object_id": v25,
            },
            headers=MUTATION,
        )
        assert task.status_code == 201, task.text

    with (
        TestClient(app, base_url=ORIGIN) as f1,
        TestClient(app, base_url=ORIGIN) as f2,
    ):
        assert login(f1, "F1").status_code == 200
        assert login(f2, "F2").status_code == 200
        assert (
            f1.post("/api/tags", json={"name": "Salud"}, headers=MUTATION).status_code
            == 403
        ), "CP-08-06"
        assert _save(f1, v25, 1, "Uno", headers={}) == 403, "missing CSRF header"
        assert _save(f1, v25, 1, "Uno", tag_ids=[agua.json()["id"]]) == 200, "CP-08-01"
        assert _save(f2, v25, 1, "Dos") == 409, "CP-08-02"
        current = f2.get(f"/api/versions/{v25}").json()
        assert (current["revision"], current["content"]["resumen"]) == (2, "Uno")
        assert [tag["name"] for tag in current["tags"]] == ["Agua"]
        assert current["author_identifier"] == "F1"

    assert count(identity_db, "tag") == 1
    assert audit_actions(identity_db, "version") == ["version.revision_saved"]
