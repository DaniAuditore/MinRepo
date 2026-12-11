"""Drive the real HTTP application as a persisted account.

This isolated business fixture substitutes the authenticated identity. Role
and activity still come from PostgreSQL on each operation. For the actual
browser boundary see tests/integration/test_authenticated_records.py.
"""

from typing import Any
from uuid import UUID

from fastapi.testclient import TestClient
from httpx2 import Response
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
            app.dependency_overrides[current_account_id] = lambda: lambda _: account_id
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
