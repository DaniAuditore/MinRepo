import pytest
from fastapi.testclient import TestClient

from app.main import app


def test_liveness_is_read_only_and_independent_of_database(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("DATABASE_URL", "invalid")
    with TestClient(app) as client:
        live = client.get("/api/health", follow_redirects=False)
        assert live.status_code == 200
        assert live.json() == {"status": "ok"}

        denied = client.post("/api/health", follow_redirects=False)
        assert denied.status_code == 405

        missing = client.get("/api/unknown", follow_redirects=False)
        assert missing.status_code == 404
