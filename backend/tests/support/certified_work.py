"""Synthetic certified history for CU-08, using production persistence."""

import json

import pytest
from sqlalchemy import text

from app.records.version_store import append_revision


@pytest.fixture
def certified_work(identity_db, browser, task_context):
    accounts, _, assignment = task_context
    version = assignment["version_id"]
    director = browser.get("/api/auth/me").json()["id"]
    content = {
        "state": "Activa",
        "summary": "Seguimiento académico del agua",
        "periodicity": "anual",
        "chile_core_group": False,
        "co_sponsorship": False,
        "adopted_nomenclature": "SIM/RES/2025/1",
        "historical_draft": "SIM/L/2025/1",
        "adoption": "Votación",
        "chile_vote": "A favor",
        "institutional_dialogue": "Coordinación de ensayo",
    }
    with identity_db.begin() as db:
        append_revision(db, version, 2, accounts["F1"], content)
        context = (
            db.execute(
                text("""SELECT r.name, r.item FROM resolution r
                JOIN resolution_version v ON v.resolution_id = r.id WHERE v.id = :version"""),
                {"version": version},
            )
            .mappings()
            .one()
        )
        snapshot = {
            **context,
            "summary": content["summary"],
            "periodicity": content["periodicity"],
            "chile_core_group": content["chile_core_group"],
            "core_group_composition": None,
        }
        submission = db.execute(
            text("""INSERT INTO version_submission (version_id, revision_number, submitted_by)
                VALUES (:version, 2, :staff) RETURNING id"""),
            {"version": version, "staff": accounts["F1"]},
        ).scalar_one()
        certificate = db.execute(
            text("""INSERT INTO version_certification
                (version_id, submission_id, certified_by, certified_context)
                VALUES (:version, :submission, :director, CAST(:context AS jsonb))
                RETURNING id"""),
            {
                "version": version,
                "submission": submission,
                "director": director,
                "context": json.dumps(snapshot),
            },
        ).scalar_one()
        db.execute(
            text("""UPDATE resolution_version SET current_certification_id = :certificate
                WHERE id = :version"""),
            {"certificate": certificate, "version": version},
        )
        # Post-reopening state (SRS D.4): same period, Editable, separate working copy.
        append_revision(db, version, 3, director, content)
    return version


def certified_history(engine, version):
    """Capture every certificate plus its source and the independent current reference."""
    with engine.connect() as db:
        current = db.execute(
            text("""SELECT work_state, current_certification_id FROM resolution_version
                WHERE id = :version"""),
            {"version": version},
        ).one()
        history = db.execute(
            text("""SELECT to_jsonb(c), to_jsonb(s), to_jsonb(r)
                FROM version_certification c
                JOIN version_submission s ON (s.version_id, s.id) = (c.version_id, c.submission_id)
                JOIN version_revision r
                    ON (r.version_id, r.number) = (s.version_id, s.revision_number)
                WHERE c.version_id = :version ORDER BY c.id"""),
            {"version": version},
        ).all()
        totals = db.execute(
            text("""SELECT (SELECT count(*) FROM version_certification),
                (SELECT count(*) FROM version_submission)""")
        ).one()
    return current, history, totals


def audit_snapshot(engine):
    with engine.connect() as db:
        return (
            db.execute(text("SELECT to_jsonb(a) FROM audit_event a ORDER BY id"))
            .scalars()
            .all()
        )
