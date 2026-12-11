# F02/F03 unit-only coverage

These figures come from unit tests only, with no PostgreSQL. Integration and
BDD runs are **not** included.

```text
uv run --project backend --locked pytest backend/tests/unit --cov=backend/app \
  --cov-config=backend/pyproject.toml --cov-branch --cov-report=term
97 passed            # measured at 84de1ff, before tests/unit/test_http_boundary.py
```

| Module | Stmts | Miss | Branch | BrPart | Cover |
|---|---|---|---|---|---|
| `app/cdh_sessions/domain.py` | 81 | 0 | 32 | 0 | 100% |
| `app/cdh_sessions/service.py` | 39 | 0 | 10 | 0 | 100% |
| `app/cdh_sessions/api.py` | 60 | 12 | 0 | 0 | 80% |
| `app/cdh_sessions/repository.py` | 42 | 21 | 4 | 0 | 46% |
| `app/records/domain.py` | 164 | 0 | 28 | 0 | 100% |
| `app/records/service.py` | 211 | 5 | 84 | 5 | 97% |
| `app/records/api.py` | 155 | 31 | 4 | 0 | 78% |
| `app/records/repository.py` | 95 | 60 | 14 | 0 | 32% |
| `app/core/*` (actor, audit, errors, sql_actor, database) | 82 | 10 | 2 | 0 | 71–95% |
| **Backend total** (incl. F00 code) | 944 | 139 | 178 | 5 | **85%** |

The `Cover` column combines lines and branches, as coverage.py reports it.
The SQL repositories are verified against real PostgreSQL by the integration
suite. They are not unit-tested, because the only double would be a mocked
database. That is the justified scope exception per module. Domain rules and
service orchestration are at 97–100%.

### After the HTTP-boundary unit tests (added after GREEN, not a TDD cycle)

`tests/unit/test_http_boundary.py` unit-tests route parsing, status codes and
response shapes, using the in-memory persistence double instead of PostgreSQL.
Same command: **101 passed**.

| Package | Lines | Branches |
|---|---|---|
| `app/cdh_sessions` | 197/222 = 88.7% | 42/46 = 91.3% |
| `app/records` | 556/625 = 89.0% | 111/130 = 85.4% |
| `app/core` | 77/82 = 93.9% | 2/2 = 100% |
| **Backend total** | **845/944 = 89.5%** | **155/178 = 87.1%** |

Per file: `cdh_sessions/api.py` 93% and `records/api.py` 97%. The
repositories stay at 46% and 32%, for the reason given above.

Frontend (`npm run coverage`, Vitest + V8, component tests with a stubbed
network): statements 95.26%, **branches 88.41%**, functions 95.58%, **lines
95.81%** over all `src/` files.
