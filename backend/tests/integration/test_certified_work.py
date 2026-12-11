from uuid import uuid4

import pytest
from alembic import command
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from app.main import app
from tests.identity_support import MUTATION, ORIGIN, browser, identity_db, login
from tests.integration.test_tasks import task_context
from tests.integration.test_version_work import grant, save, work_path
from tests.support.certified_work import (
    audit_snapshot,
    certified_history,
    certified_work,
)
from tests.support.database import alembic_config

__all__ = ["browser", "certified_work", "identity_db", "task_context"]


def test_cp_08_04_creates_catalog_tag_without_touching_certificate(
    identity_db, browser, certified_work
):
    before = certified_history(identity_db, certified_work)
    (state, current), [(certificate, _, revision)], totals = before
    assert state == "Editable"
    assert str(current) == certificate["id"]
    assert totals == (1, 1)
    assert revision["number"] == 2
    assert certificate["certified_context"]["item"] == "III"

    audit = audit_snapshot(identity_db)
    result = browser.post("/api/tags", headers=MUTATION, json={"name": "Salud"})
    assert result.status_code == 201
    tag = result.json()
    assert browser.get("/api/tags").json() == [tag]
    assert tag["name"] == "Salud"
    assert certified_history(identity_db, certified_work) == before

    assert_one_audit(
        identity_db,
        audit,
        "tag.create",
        "thematic_tag",
        tag["id"],
        browser.get("/api/auth/me").json()["id"],
        {"name": "Salud"},
    )


@pytest.mark.parametrize(
    "with_certificate", [True, False], ids=["certified", "uncertified"]
)
def test_cp_08_05_edits_only_the_work_revision(
    identity_db, browser, task_context, request, with_certificate
):
    accounts, _, assignment = task_context
    version = assignment["version_id"]
    if with_certificate:
        assert request.getfixturevalue("certified_work") == version
    grant(browser, assignment, accounts["F1"])
    response = browser.post("/api/tags", headers=MUTATION, json={"name": "Agua"})
    assert response.status_code == 201
    tag = response.json()
    before = certified_history(identity_db, version)
    (state, current), history, totals = before
    assert state == "Editable"
    if with_certificate:
        [(certificate, submission, revision)] = history
        assert str(current) == certificate["id"]
        assert submission["revision_number"] == revision["number"] == 2
        assert revision["author_id"] == accounts["F1"]
        assert (
            certificate["certified_context"]["summary"]
            == revision["content"]["summary"]
        )
        assert totals == (1, 1)
    else:
        assert current is None and history == [] and totals == (0, 0)

    path = work_path(assignment)
    with TestClient(app, base_url=ORIGIN) as staff:
        assert login(staff, "F1").status_code == 200
        opened = staff.get(path)
        assert opened.status_code == 200
        draft = opened.json()
        assert draft["number"] == (3 if with_certificate else 1)
        assert not draft["content"].get("tags")
        audit = audit_snapshot(identity_db)
        saved = save(staff, path, draft["number"], tag_ids=[tag["id"]])
        assert saved.status_code == 200
        working = saved.json()
        assert staff.get(path).json() == working

    assert working["number"] == draft["number"] + 1
    assert working["content"] == {**draft["content"], "tags": [tag]}
    assert working["author_id"] == accounts["F1"]
    assert certified_history(identity_db, version) == before
    assert_one_audit(
        identity_db,
        audit,
        "resolution_version.edited",
        "resolution_version",
        version,
        accounts["F1"],
        {
            "resolution_id": task_context[1]["id"],
            "previous_revision": draft["number"],
            "revision": working["number"],
            "fields": {"tags": {"before": None, "after": [tag]}},
        },
    )


def assert_one_audit(engine, before, action, object_type, object_id, actor, changes):
    after = audit_snapshot(engine)
    assert after[:-1] == before
    assert {
        key: after[-1][key]
        for key in ("action", "object_type", "object_id", "actor_id", "changes")
    } == {
        "action": action,
        "object_type": object_type,
        "object_id": object_id,
        "actor_id": actor,
        "changes": changes,
    }


def test_certified_history_rejects_rewrites_and_invalid_references(
    identity_db, certified_work, task_context
):
    before = certified_history(identity_db, certified_work)
    _, [(certificate, submission, _)], _ = before
    params = {
        "version": certified_work,
        "certificate": certificate["id"],
        "submission": submission["id"],
        "actor": task_context[0]["F1"],
        "missing": uuid4(),
    }
    with identity_db.begin() as db:
        params["other"] = db.execute(
            text("""INSERT INTO resolution (operation_key, name, item, context, reference,
                   sensitivity, created_by)
                VALUES (:missing, 'Ensayo adicional', 'III', 'Ensayo', 'SIM/2', 'baja', :actor)
                RETURNING id"""),
            params,
        ).scalar_one()
        params["other"] = db.execute(
            text("""INSERT INTO resolution_version (resolution_id, year, session_id, created_by)
                SELECT :other, year, session_id, :actor FROM resolution_version
                WHERE id = :version RETURNING id"""),
            params,
        ).scalar_one()
        for statement, state in [
            (
                "UPDATE resolution_version SET current_certification_id = :certificate WHERE id = :other",
                "23503",
            ),
            (
                "UPDATE resolution_version SET current_certification_id = :missing WHERE id = :version",
                "23503",
            ),
            (
                """INSERT INTO version_submission (version_id, revision_number, submitted_by)
                VALUES (:other, 2, :actor)""",
                "23503",
            ),
            (
                """INSERT INTO version_certification (version_id, submission_id, certified_by, certified_context)
                SELECT :other, submission_id, certified_by, certified_context
                FROM version_certification WHERE id = :certificate""",
                "23503",
            ),
            (
                """INSERT INTO version_certification (version_id, submission_id, certified_by, certified_context)
                SELECT version_id, submission_id, certified_by, certified_context
                FROM version_certification WHERE id = :certificate""",
                "23505",
            ),
            (
                "UPDATE version_revision SET content = '{}' WHERE version_id = :version AND number = 2",
                "23000",
            ),
            (
                "DELETE FROM version_revision WHERE version_id = :version AND number = 2",
                "23000",
            ),
            (
                "UPDATE version_submission SET revision_number = 3 WHERE id = :submission",
                "23000",
            ),
            ("DELETE FROM version_submission WHERE id = :submission", "23000"),
            (
                """UPDATE version_certification SET certified_context = '{"name":"Reescrito"}'
                WHERE id = :certificate""",
                "23000",
            ),
            ("DELETE FROM version_certification WHERE id = :certificate", "23000"),
        ]:
            with pytest.raises(IntegrityError) as rejected, db.begin_nested():
                db.execute(text(statement), params)
            assert rejected.value.orig.sqlstate == state
        with pytest.raises(IntegrityError, match="cannot downgrade"), db.begin_nested():
            command.downgrade(alembic_config(db), "0009_task_progress_key")
    assert certified_history(identity_db, certified_work) == before


def test_multiple_certificates_keep_an_independent_current_reference(
    identity_db, certified_work
):
    before, [(certificate, _, revision)], _ = certified_history(
        identity_db, certified_work
    )
    with identity_db.begin() as db:
        db.execute(
            text("""UPDATE resolution SET name = 'Encabezado actualizado'
                WHERE id = (SELECT resolution_id FROM resolution_version WHERE id = :version)"""),
            {"version": certified_work},
        )
        historic = db.execute(
            text("""WITH previous_submission AS (
                INSERT INTO version_submission (version_id, revision_number, submitted_by)
                SELECT version_id, revision_number, submitted_by FROM version_submission
                WHERE version_id = :version RETURNING version_id, id
            )
            INSERT INTO version_certification (version_id, submission_id, certified_by, certified_context)
            SELECT s.version_id, s.id, c.certified_by, c.certified_context
            FROM previous_submission s JOIN version_certification c ON c.version_id = s.version_id
            RETURNING id"""),
            {"version": certified_work},
        ).scalar_one()
    current, history, totals = certified_history(identity_db, certified_work)
    assert current == before
    assert totals == (2, 2)
    assert {row[0]["id"] for row in history} == {certificate["id"], str(historic)}
    assert all(
        row[0]["certified_context"] == certificate["certified_context"]
        for row in history
    )
    assert all(row[2] == revision for row in history)
