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

**Chronology and its limit:** before creating detached GREEN `fd9413c` and bringing it onto the feature branch as `688bd6d`, the parent ran `uv run --locked pytest tests/integration -q` in the isolated backend directory with the disposable `TEST_DATABASE_URL`. The contemporaneous console recorded `2 passed, 1 warning in 2.34s`, followed by the BDD and offline Alembic checks. That suite included `test_health_reports_ok`. The record in this Markdown file was committed **after** GREEN; the Git tree alone does not prove the pre-commit execution time. No retroactive RED or rewritten history.
