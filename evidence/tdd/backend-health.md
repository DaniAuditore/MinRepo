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

## GREEN on the feature branch

RED `f702a22` was replayed by the parent: one collected HTTP assertion, `404 != 200` (exit 1). Only then was the worker authorized to add the typed route. GREEN `688bd6d`: the same test now checks both status and payload; the integration suite passed with a genuine isolated PostgreSQL migration. No business RF/CU is claimed. After moving infrastructure files, unit (11), integration (2) and Spanish BDD (1) passed again.
