import pytest

from app.core.database import database_engine


def test_sync_engine_uses_configured_database(monkeypatch: pytest.MonkeyPatch) -> None:
    url = "postgresql+psycopg://localhost:5432/example"
    monkeypatch.setenv("DATABASE_URL", url)
    engine = database_engine()
    try:
        assert str(engine.url) == url
        assert not engine.dialect.is_async
    finally:
        engine.dispose()


def test_no_fallback_to_test_database(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv("TEST_DATABASE_URL", "postgresql+psycopg://localhost/psmr_test")
    with pytest.raises(KeyError, match="DATABASE_URL"):
        database_engine()
