"""Four pairs of real API transactions. Each observation uses a fresh transaction."""

from hashlib import sha256
from uuid import UUID, uuid4

from fastapi.testclient import TestClient
from sqlalchemy import text

from app.main import app
from tests.identity_support import (
    COOKIE,
    MUTATION,
    ORIGIN,
    bootstrap,
    create_account,
    login,
)
from tests.support.database import count
from tests.support.records import REQUEST


def rows(engine, sql):
    with engine.connect() as db:
        return db.execute(text(sql)).all()


def snapshot(engine):
    """Include secondary rows and audit data, without copying secrets to diagnostics."""
    with engine.connect() as db:
        queries = {
            "account": "SELECT id, identifier, role, active, created_at FROM account ORDER BY id",
            "request": "SELECT * FROM classification_request ORDER BY id",
            "draft": "SELECT * FROM classification_request_revision ORDER BY request_id, revision",
            "decision": "SELECT * FROM classification_decision ORDER BY id",
            "resolution": "SELECT * FROM resolution ORDER BY id",
            "version": "SELECT * FROM resolution_version ORDER BY id",
            "revision": "SELECT * FROM version_revision ORDER BY version_id, number",
            "assignment": "SELECT * FROM task ORDER BY id",
            "audit": "SELECT * FROM audit_event ORDER BY id",
        }
        return {key: db.execute(text(query)).all() for key, query in queries.items()}


def events(engine):
    return rows(
        engine,
        "SELECT action, actor_id, object_type, object_id, changes FROM audit_event ORDER BY id",
    )


def revisions(engine):
    return rows(
        engine,
        "SELECT version_id, number, author_id, content FROM version_revision ORDER BY number",
    )


def assert_conflict(response, message, engine, before):
    assert response.status_code == 409
    assert response.json() == {"detail": {"message": message}}
    assert snapshot(engine) == before


def test_it01_login(identity_db, browser):
    owner = bootstrap(identity_db)
    before = snapshot(identity_db)

    result = login(browser, "D1")

    assert result.status_code == 200
    account = result.json()
    assert (
        account["id"],
        account["identifier"],
        account["role"],
        account["active"],
    ) == (
        str(owner.id),
        "D1",
        "Dirección",
        True,
    )
    flags = result.headers["set-cookie"].split("; ")[1:]
    assert {"HttpOnly", "Secure", "Max-Age=28800"} <= set(flags)
    digest = sha256(browser.cookies[COOKIE].encode()).digest()
    with identity_db.connect() as db:
        session = db.execute(
            text("""
            SELECT account_id, digest = :digest, revoked_at, extract(epoch FROM expires_at - issued_at)
            FROM auth_session
        """),
            {"digest": digest},
        ).one()
    assert session == (owner.id, True, None, 28800)
    current = browser.get("/api/auth/me")
    assert current.status_code == 200
    assert current.json() == account
    assert snapshot(identity_db) == before


def test_it02_rollback(identity_db, failed_commit):
    bootstrap(identity_db)
    before = snapshot(identity_db)
    with TestClient(app, base_url=ORIGIN, raise_server_exceptions=False) as client:
        result = login(client, "D1")
        assert result.status_code == 500
        assert result.text == "Internal Server Error"
        assert "set-cookie" not in result.headers
        assert COOKIE not in client.cookies
    assert rows(
        identity_db, "SELECT is_called, last_value FROM session_commit_attempt"
    ) == [(True, 1)]
    assert count(identity_db, "auth_session") == 0
    assert snapshot(identity_db) == before


def test_it03_approve(identity_db, browser, director, pending, sessions):
    path, payload = pending
    request = UUID(path.split("/")[-2])
    prior = events(identity_db)
    assert count(identity_db, "resolution") == 0

    result = browser.post(path, headers=MUTATION, json=payload)

    assert result.status_code == 200
    body = result.json()
    assert body["replayed"] is False
    assert body["request"]["id"] == str(request)
    assert body["request"]["status"] == "Aprobada"
    resolution, version = UUID(body["resolution_id"]), UUID(body["version_id"])
    assert rows(
        identity_db, "SELECT id, status, revision FROM classification_request"
    ) == [(request, "Aprobada", 1)]
    assert rows(
        identity_db,
        """
        SELECT request_id, request_revision, decision, sensitivity, year, session_id, decided_by
        FROM classification_decision
    """,
    ) == [(request, 1, "Aprobada", "alta", 2025, sessions["S25"], director)]
    assert rows(
        identity_db,
        "SELECT id, request_id, sensitivity, name, created_by FROM resolution",
    ) == [(resolution, request, "alta", REQUEST["name"], director)]
    assert rows(
        identity_db,
        """
        SELECT id, resolution_id, year, session_id, work_state, created_by FROM resolution_version
    """,
    ) == [(version, resolution, 2025, sessions["S25"], "Editable", director)]
    assert revisions(identity_db) == [(version, 1, director, {})]
    assert events(identity_db) == [
        *prior,
        (
            "classification_request.approved",
            director,
            "classification_request",
            request,
            {"revision": 1, "resolution_id": str(resolution)},
        ),
        (
            "resolution.created",
            director,
            "resolution",
            resolution,
            {
                "name": REQUEST["name"],
                "item": "III",
                "sensitivity": "alta",
                "request_id": str(request),
            },
        ),
        (
            "resolution_version.created",
            director,
            "resolution_version",
            version,
            {
                "resolution_id": str(resolution),
                "year": 2025,
                "session_id": payload["session_id"],
                "work_state": "Editable",
            },
        ),
    ]


def test_it04_conflicting_approval(identity_db, browser, pending):
    path, payload = pending
    assert browser.post(path, headers=MUTATION, json=payload).status_code == 200
    before = snapshot(identity_db)
    assert [row.sensitivity for row in before["decision"]] == ["alta"]
    assert (
        len(before["resolution"])
        == len(before["version"])
        == len(before["revision"])
        == 1
    )

    result = browser.post(
        path, headers=MUTATION, json={**payload, "sensitivity": "baja"}
    )

    assert_conflict(
        result, "La aprobación registrada tiene otros datos", identity_db, before
    )


def save(client, path, summary):
    return client.put(
        path,
        headers=MUTATION,
        json={"expected_revision": 1, "changes": {"summary": summary}},
    )


def test_it05_edit(identity_db, staff, assigned, resolution, director):
    version = UUID(assigned["version_id"])
    author = UUID(assigned["assignee_id"])
    before = snapshot(identity_db)
    prior = events(identity_db)

    result = save(staff, f"/api/versions/{version}/work", "Síntesis F1")

    assert result.status_code == 200
    body = result.json()
    assert body["number"] == 2
    assert body["content"] == {"summary": "Síntesis F1"}
    assert body["author_id"] == str(author)
    assert body["version_id"] == str(version)
    assert revisions(identity_db) == [
        (version, 1, director, {}),
        (version, 2, author, {"summary": "Síntesis F1"}),
    ]
    after = snapshot(identity_db)
    assert before["assignment"] == after["assignment"]
    assert before["version"] == after["version"]
    assert events(identity_db) == [
        *prior,
        (
            "resolution_version.edited",
            author,
            "resolution_version",
            version,
            {
                "resolution_id": resolution["id"],
                "previous_revision": 1,
                "revision": 2,
                "fields": {"summary": {"before": None, "after": "Síntesis F1"}},
            },
        ),
    ]


def test_it06_stale_edit(identity_db, browser, staff, assigned):
    second = create_account(browser, "F2", "Funcionario")
    assert second.status_code == 201
    task = {
        **assigned,
        "assignee_id": second.json()["id"],
        "operation_key": str(uuid4()),
    }
    assert browser.post("/api/tasks", headers=MUTATION, json=task).status_code == 201
    path = f"/api/versions/{assigned['version_id']}/work"
    with TestClient(app, base_url=ORIGIN) as other:
        assert login(other, "F2").status_code == 200
        assert other.get(path).json()["number"] == 1
        assert save(staff, path, "Síntesis F1").status_code == 200
        before = snapshot(identity_db)
        assert len(before["revision"]) == 2
        saved = before["revision"][-1]
        assert (saved.number, saved.author_id, saved.content) == (
            2,
            UUID(assigned["assignee_id"]),
            {"summary": "Síntesis F1"},
        )

        result = save(other, path, "Cambio F2")

    assert_conflict(
        result,
        "Otro usuario guardó una revisión. Recargue antes de volver a editar",
        identity_db,
        before,
    )


def test_it07_period(identity_db, staff, sessions, resolution, director):
    actor = UUID(staff.get("/api/auth/me").json()["id"])
    original = UUID(resolution["versions"][0]["id"])
    before = snapshot(identity_db)
    prior = events(identity_db)
    payload = {"year": 2024, "session_id": str(sessions["S24"])}

    result = staff.post(
        f"/api/resolutions/{resolution['id']}/versions", headers=MUTATION, json=payload
    )

    assert result.status_code == 201
    version = UUID(result.json()["id"])
    assert version != original
    assert result.json() == {
        **payload,
        "id": str(version),
        "work_state": "Editable",
        "session_label": "Ordinaria 01/2024",
    }
    after = snapshot(identity_db)
    assert after["resolution"] == before["resolution"]
    assert before["version"][0] in after["version"]
    assert before["revision"][0] in after["revision"]
    assert rows(
        identity_db,
        """
        SELECT v.id, v.resolution_id, v.year, v.session_id, v.created_by, v.work_state,
               r.number, r.author_id, r.content
        FROM resolution_version v LEFT JOIN version_revision r ON r.version_id = v.id
        ORDER BY v.year
    """,
    ) == [
        (
            version,
            UUID(resolution["id"]),
            2024,
            sessions["S24"],
            actor,
            "Editable",
            1,
            actor,
            {},
        ),
        (
            original,
            UUID(resolution["id"]),
            2025,
            sessions["S25"],
            director,
            "Editable",
            1,
            director,
            {},
        ),
    ]
    assert events(identity_db) == [
        *prior,
        (
            "resolution_version.created",
            actor,
            "resolution_version",
            version,
            {**payload, "resolution_id": resolution["id"], "work_state": "Editable"},
        ),
    ]


def test_it08_duplicate_period(identity_db, staff, sessions, resolution):
    before = snapshot(identity_db)
    assert len(before["version"]) == len(before["revision"]) == 1
    assert before["version"][0].session_id == sessions["S25"]

    result = staff.post(
        f"/api/resolutions/{resolution['id']}/versions",
        headers=MUTATION,
        json={"year": 2025, "session_id": str(sessions["S25"])},
    )

    assert_conflict(
        result,
        "Ya existe una versión para esa resolución, año y sesión",
        identity_db,
        before,
    )
