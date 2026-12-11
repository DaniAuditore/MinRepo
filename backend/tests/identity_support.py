import os

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, inspect, text

from app.main import app
from tests.db_target import isolated_target

ORIGIN = "https://psmr.test"
MUTATION = {"Origin": ORIGIN, "X-PSMR-Request": "1"}
PASSWORD = "synthetic-identity-test-only"
COOKIE = "psmr_session"


@pytest.fixture
def identity_db(monkeypatch):
    target = os.environ.get("TEST_DATABASE_URL")
    if target is None:
        pytest.skip("TEST_DATABASE_URL not set")
    url = isolated_target(target)
    assert not any(name.startswith("PG") for name in os.environ)
    monkeypatch.setenv("DATABASE_URL", target)
    monkeypatch.setenv("PSMR_TRUSTED_ORIGIN", ORIGIN)
    engine = create_engine(url, connect_args={"hostaddr": "127.0.0.1"})
    config = Config("alembic.ini")
    migrated = False
    try:
        with engine.begin() as connection:
            assert connection.execute(
                text("SELECT current_database(), current_user")
            ).one() == ("psmr_test", "psmr_test")
            assert not inspect(connection).get_table_names()
            config.attributes["connection"] = connection
            command.upgrade(config, "head")
        migrated = True
        yield engine
    finally:
        try:
            if migrated:
                with engine.begin() as connection:
                    config.attributes["connection"] = connection
                    connection.execute(
                        text(
                            "DELETE FROM audit_event WHERE action = 'account.bootstrap'"
                        )
                    )
                    command.downgrade(config, "base")
                    connection.execute(text("DROP TABLE alembic_version"))
        finally:
            engine.dispose()


@pytest.fixture
def browser(identity_db):
    with TestClient(app, base_url=ORIGIN) as client:
        yield client


def login(client, identifier, password=PASSWORD, headers=MUTATION):
    return client.post(
        "/api/auth/login",
        json={"identifier": identifier, "password": password},
        headers=headers,
    )


def create_account(client, identifier, role):
    return client.post(
        "/api/accounts",
        json={"identifier": identifier, "role": role, "password": PASSWORD},
        headers=MUTATION,
    )


def bootstrap(engine):
    from app.identity.service import bootstrap_director

    return bootstrap_director(engine, "D1", PASSWORD)
