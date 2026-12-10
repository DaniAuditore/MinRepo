import os
from collections.abc import Iterator

import pytest
from alembic import command
from alembic.config import Config
from alembic.runtime.migration import MigrationContext
from sqlalchemy import Connection, create_engine, inspect, text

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
    command.upgrade(config, "head")
    assert (
        MigrationContext.configure(test_db_connection).get_current_revision()
        == "0001_baseline"
    )
    assert inspect(test_db_connection).get_table_names() == ["alembic_version"]
