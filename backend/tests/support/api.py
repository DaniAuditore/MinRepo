"""Drive the real HTTP application as a persisted account.

F01 has not integrated authentication yet. Tests replace only the dependency
that resolves the *authenticated account id*; role and activity are still
reloaded from PostgreSQL by the application on every operation.
"""

from typing import Any
from uuid import UUID

from fastapi.testclient import TestClient
from httpx import Response
from sqlalchemy import Engine

from app.core.actor import current_account_id
from app.core.database import get_engine
from app.main import app


class ApiAs:
    def __init__(self, engine: Engine, account_id: UUID | None) -> None:
        self.engine = engine
        self.account_id = account_id

    def request(self, method: str, url: str, **kwargs: Any) -> Response:
        app.dependency_overrides[get_engine] = lambda: self.engine
        if self.account_id is not None:
            account_id = self.account_id
            app.dependency_overrides[current_account_id] = lambda: account_id
        try:
            with TestClient(app) as client:
                return client.request(method, url, follow_redirects=False, **kwargs)
        finally:
            app.dependency_overrides.clear()

    def get(self, url: str, **kwargs: Any) -> Response:
        return self.request("GET", url, **kwargs)

    def post(self, url: str, **kwargs: Any) -> Response:
        return self.request("POST", url, **kwargs)

    def put(self, url: str, **kwargs: Any) -> Response:
        return self.request("PUT", url, **kwargs)
