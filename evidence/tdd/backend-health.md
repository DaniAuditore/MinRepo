# S3 health check: RED

Scope: infrastructure, not a CU.

The HTTP test reached the empty FastAPI app. `GET /api/health` returned 404,
not the required 200. No database or running server was needed.

From `backend/`, with Python 3.12 and uv installed:

```console
$ uv sync --locked
$ uv run pytest tests/integration/test_health.py -q
```

Observed with uv 0.10.9 and CPython 3.12.13: sync exited 0; pytest exited 1.
`tests/integration/test_health.py::test_health_reports_ok` failed at
`assert response.status_code == 200` with `assert 404 == 200`. Result:
1 failed, 1 warning (Starlette's HTTPX TestClient deprecation). The JSON
assertion follows the status assertion and was not reached.
