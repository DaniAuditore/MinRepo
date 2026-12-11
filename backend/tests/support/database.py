"""Real PostgreSQL fixtures for integration and BDD suites (never the dev database)."""

import os
from collections.abc import Iterator
from pathlib import Path
from uuid import UUID

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import Connection, Engine, create_engine, inspect, text

from tests.db_target import isolated_target

BACKEND = Path(__file__).resolve().parents[2]

# F-D (SRS p. 53): synthetic roles; X1 is a deactivated Funcionario.
SYNTHETIC_ACCOUNTS = {
    "D1": ("Dirección", True),
    "D2": ("Dirección", True),
    "F1": ("Funcionario", True),
    "F2": ("Funcionario", True),
    "A1": ("ACADE", True),
    "P1": ("Pregrado", True),
    "X1": ("Funcionario", False),
}


def alembic_config(connection: Connection) -> Config:
    config = Config(str(BACKEND / "alembic.ini"))
    config.attributes["connection"] = connection
    return config


@pytest.fixture(scope="module")
def db_engine() -> Iterator[Engine]:
    target = os.environ.get("TEST_DATABASE_URL")
    if target is None:
        pytest.skip("TEST_DATABASE_URL not set; PostgreSQL behaviour not verified")
    url = isolated_target(target)
    if any(name.startswith("PG") for name in os.environ):
        pytest.fail(
            "Unset libpq environment overrides for the isolated test", pytrace=False
        )
    engine = create_engine(
        url, connect_args={"hostaddr": "127.0.0.1", "connect_timeout": 3}
    )
    try:
        with engine.begin() as connection:
            assert not inspect(connection).get_table_names(), (
                "Test database must be empty"
            )
            command.upgrade(alembic_config(connection), "head")
        yield engine
    finally:
        with engine.begin() as connection:
            command.downgrade(alembic_config(connection), "base")
            connection.exec_driver_sql("DROP TABLE IF EXISTS alembic_version")
        engine.dispose()


def _business_tables(connection: Connection) -> list[str]:
    return [
        name
        for name in inspect(connection).get_table_names()
        if name != "alembic_version"
    ]


@pytest.fixture
def accounts(db_engine: Engine) -> dict[str, UUID]:
    """Empty every business table, then seed the synthetic F-D accounts."""
    with db_engine.begin() as connection:
        tables = ", ".join(_business_tables(connection))
        connection.exec_driver_sql(f"TRUNCATE {tables} RESTART IDENTITY CASCADE")
        ids: dict[str, UUID] = {}
        for identifier, (role, active) in SYNTHETIC_ACCOUNTS.items():
            ids[identifier] = connection.execute(
                text(
                    "INSERT INTO account (identifier, role, active, password_hash) "
                    "VALUES (:identifier, :role, :active, 'synthetic-not-a-credential') "
                    "RETURNING id"
                ),
                {"identifier": identifier, "role": role, "active": active},
            ).scalar_one()
    return ids


def count(engine: Engine, table: str, where: str = "true", **params: object) -> int:
    with engine.connect() as connection:
        return connection.execute(
            text(f"SELECT count(*) FROM {table} WHERE {where}"), params
        ).scalar_one()


def audit_actions(engine: Engine, object_type: str) -> list[str]:
    with engine.connect() as connection:
        return list(
            connection.execute(
                text(
                    "SELECT action FROM audit_event WHERE object_type = :type "
                    "ORDER BY id"
                ),
                {"type": object_type},
            ).scalars()
        )


def seed_sessions(engine: Engine, created_by: UUID) -> dict[str, UUID]:
    """F-S (SRS p. 53): synthetic S24, S25 ordinary and S26 extraordinary."""
    rows = {
        "S24": ("Ordinaria", 1, 2024, None, "Confirmadas", "2024-04-01", "2024-04-05"),
        "S25": ("Ordinaria", 1, 2025, None, "Confirmadas", "2025-04-01", "2025-04-05"),
        "S26": ("Extraordinaria", 1, 2026, "Ensayo", "Por confirmar", None, None),
    }
    ids: dict[str, UUID] = {}
    with engine.begin() as connection:
        for label, values in rows.items():
            kind, number, year, topic, status, starts, ends = values
            ids[label] = connection.execute(
                text(
                    "INSERT INTO cdh_session (kind, number, year, topic, date_status, "
                    "starts_on, ends_on, created_by) VALUES (:kind, :number, :year, "
                    ":topic, :status, CAST(:starts AS date), CAST(:ends AS date), :actor) "
                    "RETURNING id"
                ),
                {
                    "kind": kind,
                    "number": number,
                    "year": year,
                    "topic": topic,
                    "status": status,
                    "starts": starts,
                    "ends": ends,
                    "actor": created_by,
                },
            ).scalar_one()
    return ids
