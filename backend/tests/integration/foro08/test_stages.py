"""Incremental checks. These are separate from the eight acceptance cases."""

from uuid import uuid4

import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from app.records.domain import Period, ResolutionDraft
from app.records.repository import SqlRecordsStore
from app.records.service import add_period
from tests.support.database import seed_sessions
from tests.support.records import REQUEST


@pytest.fixture
def catalog(db_engine, accounts):
    actor = accounts["D1"]
    sessions = seed_sessions(db_engine, actor)
    with db_engine.begin() as db:
        store = SqlRecordsStore(db)
        resolution = store.insert_resolution(
            ResolutionDraft(**REQUEST, sensitivity="baja"), actor, None, uuid4()
        )
        assert resolution is not None
        version = store.insert_version(resolution, Period(2025, sessions["S25"]), actor)
        assert version is not None
    return resolution, version, sessions["S24"]


def test_bottom_up_repository_rolls_back_on_session_mismatch(
    db_engine, accounts, catalog
):
    resolution, first, session = catalog
    with pytest.raises(IntegrityError) as failure, db_engine.begin() as db:
        store = SqlRecordsStore(db)
        period = Period(2024, session)
        assert store.insert_version(resolution, period, accounts["F1"]) is not None
        assert store.insert_version(resolution, period, accounts["F1"]) is None
        store.insert_version(resolution, Period(2023, session), accounts["F1"])
    assert failure.value.orig.diag.constraint_name == "version_session"
    with db_engine.connect() as db:
        assert db.execute(text("SELECT id, year FROM resolution_version")).one() == (
            first,
            2025,
        )
        assert db.execute(
            text("SELECT version_id, number FROM version_revision")
        ).one() == (first, 1)


def test_bottom_up_service_commits_period_and_audit(db_engine, accounts, catalog):
    resolution, _, session = catalog
    actor = accounts["F1"]
    with db_engine.begin() as db:
        added = add_period(SqlRecordsStore(db), actor, resolution, None, session)
    assert (added.year, added.work_state) == (2024, "Editable")
    with db_engine.connect() as db:
        assert db.execute(
            text("""
            SELECT v.id, v.resolution_id, v.session_id, r.author_id, r.number, a.action, a.actor_id
            FROM resolution_version v JOIN version_revision r ON r.version_id = v.id
            JOIN audit_event a ON a.object_id = v.id
        """)
        ).one() == (
            added.id,
            resolution,
            session,
            actor,
            1,
            "resolution_version.created",
            actor,
        )
