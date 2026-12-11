import os
from collections.abc import Iterator
from uuid import uuid4

import pytest
from alembic import command
from alembic.config import Config
from alembic.runtime.migration import MigrationContext
from sqlalchemy import Connection, create_engine, inspect, text
from sqlalchemy.exc import IntegrityError

from tests.db_target import isolated_target


@pytest.fixture
def test_db_connection() -> Iterator[Connection]:
    target = os.environ.get("TEST_DATABASE_URL")
    if target is None:
        pytest.skip("TEST_DATABASE_URL not set; PostgreSQL migration not verified")
    url = isolated_target(target)
    if any(name.startswith("PG") for name in os.environ):
        pytest.fail(
            "Unset libpq environment overrides for the isolated test", pytrace=False
        )
    engine = create_engine(
        url, connect_args={"hostaddr": "127.0.0.1", "connect_timeout": 3}
    )
    try:
        with engine.connect() as connection, connection.begin() as transaction:
            identity = connection.execute(
                text("SELECT current_database(), current_user")
            ).one()
            assert identity == ("psmr_test", "psmr_test")
            assert not inspect(connection).get_table_names(), (
                "Test database must be empty"
            )
            try:
                yield connection
            finally:
                transaction.rollback()
    finally:
        engine.dispose()


def test_baseline_records_only_the_migration_revision(
    test_db_connection: Connection,
) -> None:
    config = Config("alembic.ini")
    config.attributes["connection"] = test_db_connection
    command.upgrade(config, "0001_baseline")
    assert (
        MigrationContext.configure(test_db_connection).get_current_revision()
        == "0001_baseline"
    )
    assert inspect(test_db_connection).get_table_names() == ["alembic_version"]


def test_identity_storage_enforces_roles_and_preserves_baseline_on_downgrade(
    test_db_connection: Connection,
) -> None:
    db = test_db_connection
    config = Config("alembic.ini")
    config.attributes["connection"] = db
    command.upgrade(config, "0002_identity")
    assert {"account", "auth_session", "audit_event"} <= set(
        inspect(db).get_table_names()
    )
    insert = text(
        "INSERT INTO account (identifier, role, password_hash) "
        "VALUES (:identifier, :role, 'synthetic-test-placeholder')"
    )
    db.execute(insert, {"identifier": "D1", "role": "Dirección"})
    for identifier, role in [("D2", "unknown"), ("D1", "Dirección")]:
        with pytest.raises(IntegrityError), db.begin_nested():
            db.execute(insert, {"identifier": identifier, "role": role})
    assert db.execute(text("SELECT identifier, active FROM account")).one() == (
        "D1",
        True,
    )
    command.downgrade(config, "0001_baseline")
    assert inspect(db).get_table_names() == ["alembic_version"]


def test_identity_references_and_temporal_bounds(
    test_db_connection: Connection,
) -> None:
    db = test_db_connection
    config = Config("alembic.ini")
    config.attributes["connection"] = db
    command.upgrade(config, "0002_identity")
    sql = db.exec_driver_sql
    fks = sql("""SELECT conrelid::regclass::text, confrelid::regclass::text, confdeltype
                 FROM pg_constraint WHERE contype = 'f' AND conrelid IN
                 ('auth_session'::regclass, 'audit_event'::regclass)""").all()
    assert set(fks) == {
        ("auth_session", "account", "r"),
        ("audit_event", "account", "r"),
    }

    def snapshot():
        return tuple(
            sql(f"SELECT to_jsonb(t)::text FROM {table} t ORDER BY 1").scalars().all()
            for table in ("account", "auth_session", "audit_event")
        )

    def rejected(statement, params, sqlstate):
        before = snapshot()
        with pytest.raises(IntegrityError) as error, db.begin_nested():
            db.execute(text(statement), params)
        assert error.value.orig.sqlstate == sqlstate
        assert snapshot() == before

    before = snapshot()
    transaction = db.begin_nested()
    sql("""INSERT INTO account(identifier, role, password_hash) VALUES
           ('owner','Funcionario','synthetic'), ('actor','ACADE','synthetic'),
           ('intern','Pregrado','synthetic')""")
    insert = """INSERT INTO auth_session(digest,account_id,issued_at,expires_at)
                SELECT :digest,id,now(),now()+:delta * interval '1 microsecond'
                FROM account WHERE identifier='owner'"""
    key = bytes(range(32))
    db.execute(text(insert), {"digest": key, "delta": 1})
    sql("""INSERT INTO audit_event(actor_id,action,object_type,object_id)
           SELECT a.id,'created','account',o.id FROM account a, account o
           WHERE a.identifier='actor' AND o.identifier='owner'""")
    assert sql("""SELECT s.digest, a.identifier, e.action, o.identifier,
                         e.changes, s.revoked_at, s.expires_at > s.issued_at
                  FROM audit_event e JOIN account a ON a.id=e.actor_id
                  JOIN account o ON o.id=e.object_id JOIN auth_session s ON s.account_id=o.id
               """).one() == (key, "actor", "created", "owner", {}, None, True)
    for length in (0, 31, 33):
        rejected(insert, {"digest": bytes(length), "delta": 1}, "23514")
    for delta in (-1, 0):
        rejected(insert, {"digest": bytes(32), "delta": delta}, "23514")
    rejected(insert, {"digest": key, "delta": 1}, "23505")
    for identifier in ("owner", "actor"):
        rejected(
            "DELETE FROM account WHERE identifier=:id", {"id": identifier}, "23503"
        )
    transaction.rollback()
    assert snapshot() == before


def test_fresh_identity_downgrade(test_db_connection: Connection) -> None:
    db = test_db_connection
    config = Config("alembic.ini")
    config.attributes["connection"] = db
    command.upgrade(config, "0002_identity")
    command.downgrade(config, "0001_baseline")
    assert inspect(db).get_table_names() == ["alembic_version"]
    assert MigrationContext.configure(db).get_current_revision() == "0001_baseline"


def test_task_progress_key_upgrade_preserves_legacy_audit(test_db_connection):
    db = test_db_connection
    config = Config("alembic.ini")
    config.attributes["connection"] = db
    command.upgrade(config, "0008_immutable_revisions")
    actor = db.exec_driver_sql("""
        INSERT INTO account (identifier, role, password_hash)
        VALUES ('A1', 'ACADE', 'synthetic') RETURNING id
    """).scalar_one()
    task_id = uuid4()
    insert = "INSERT INTO audit_event (actor_id, action, object_type, object_id, reason{column}) "
    insert += "VALUES (:actor, 'task.progress', 'task', :task, 'Avance'{value})"
    params = {"actor": actor, "task": task_id, "key": uuid4()}
    db.execute(text(insert.format(column="", value="")), params)

    command.upgrade(config, "head")
    assert db.exec_driver_sql("SELECT operation_key FROM audit_event").one() == (None,)
    keyed_insert = text(insert.format(column=", operation_key", value=", :key"))
    db.execute(keyed_insert, params)
    with pytest.raises(IntegrityError) as duplicate, db.begin_nested():
        db.execute(keyed_insert, params)
    assert duplicate.value.orig.sqlstate == "23505"
    assert db.exec_driver_sql("SELECT count(*) FROM audit_event").scalar_one() == 2


def test_certification_upgrade_from_0009_preserves_existing_rows(test_db_connection):
    db = test_db_connection
    config = Config("alembic.ini")
    config.attributes["connection"] = db
    command.upgrade(config, "0009_task_progress_key")
    db.exec_driver_sql("""
        INSERT INTO account (identifier, role, password_hash)
        VALUES ('D1', 'Dirección', 'synthetic')
    """)
    db.exec_driver_sql("""
        INSERT INTO cdh_session (kind, number, year, date_status, created_by)
        SELECT 'Ordinaria', 1, 2025, 'Por confirmar', id FROM account
    """)
    db.exec_driver_sql("""
        INSERT INTO resolution (operation_key, name, item, context, reference, sensitivity, created_by)
        SELECT gen_random_uuid(), 'Ensayo', 'III', 'Contexto', 'SIM/1', 'baja', id FROM account
    """)
    db.exec_driver_sql("""
        INSERT INTO resolution_version (resolution_id, year, session_id, created_by)
        SELECT r.id, s.year, s.id, r.created_by FROM resolution r CROSS JOIN cdh_session s
    """)
    db.exec_driver_sql("""
        INSERT INTO version_revision (version_id, number, content, author_id)
        SELECT id, 1, '{"summary":"Antecedente"}', created_by FROM resolution_version
    """)
    db.exec_driver_sql("""
        INSERT INTO audit_event (actor_id, action, object_type, object_id, operation_key, reason)
        SELECT created_by, 'task.progress', 'task', gen_random_uuid(), gen_random_uuid(), 'Avance'
        FROM resolution_version
    """)
    tables = (
        "account",
        "cdh_session",
        "resolution",
        "resolution_version",
        "version_revision",
        "audit_event",
    )

    def snapshot():
        return [
            db.exec_driver_sql(
                f"SELECT to_jsonb(t) - 'current_certification_id' FROM {table} t"
            ).scalar_one()
            for table in tables
        ]

    before = snapshot()
    command.upgrade(config, "head")
    assert MigrationContext.configure(db).get_current_heads() == (
        "0010_certified_history",
    )
    assert db.exec_driver_sql(
        "SELECT current_certification_id FROM resolution_version"
    ).one() == (None,)
    for table in ("version_submission", "version_certification"):
        assert db.exec_driver_sql(f"SELECT count(*) FROM {table}").scalar_one() == 0
    assert snapshot() == before
    command.downgrade(config, "0009_task_progress_key")
    assert snapshot() == before
