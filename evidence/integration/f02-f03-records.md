# F02/F03 integration and BDD evidence

Isolated PostgreSQL 17.12 test database (`psmr_test`, port 55432, tmpfs,
Compose project `psmr-martin`). Each integration/BDD module upgrades an empty
database to `head` (`0004_records`) and downgrades it to `base` when it
finishes. Every test starts by emptying the business tables and seeding the
synthetic F-D accounts (D1, D2, F1, F2, A1, P1, inactive X1).

The only replaced dependency is the one that resolves the *authenticated
account id* (F01 is not integrated). Role and active state are reloaded from
PostgreSQL by the application in every transaction, and nothing else is
stubbed: HTTP, service, SQL, constraints, locks and audit are all real.

Commands from `backend/` with `TEST_DATABASE_URL` exported:

| Suite | Command | Result |
|---|---|---|
| Unit | `uv run --locked pytest tests/unit -q` | 97 passed |
| Integration | `uv run --locked pytest tests/integration -q -rs` | 47 passed, 0 skipped |
| BDD | `uv run --locked pytest tests/bdd -q` | 23 passed (22 business scenarios + 1 infrastructure) |
| Lint | `uv run --locked ruff check .` / `ruff format --check .` | clean / 54 files formatted |

Hosted CI (`Foundation checks`, Python 3.12.13, Node 24.14.1) passed on every
GREEN push of `team/f02-f03-records`: runs 48608275488, 48609764864,
48610214004, 48610509145 and 48611582456.

## BDD scenarios (Spanish, executable glue)

| Feature | Scenarios | Tags |
|---|---|---|
| `cu16_sesiones.feature` | 4 | `@CU16 @CP16_01..04` |
| `cu04_solicitar_clasificacion.feature` | 4 | `@CU04 @CP04_01..04` |
| `cu05_resolver_clasificacion.feature` | 7 | `@CU05 @CT02` (official Annex C text) and `@CP05_01..06` |
| `cu06_crear_resolucion.feature` | 3 | `@CU06 @CP06_01..03` |
| `cu07_agregar_version.feature` | 4 | `@CU07 @CP07_01..04` |

## Beyond the designed CP

- CT-02 under real concurrency: two independent transactions. The second one is
  observed waiting on the request row lock (`pg_stat_activity`) and then replays
  the same resolution and version. Repeated 5/5.
- Forced failure while auditing during approval: HTTP 500, request still
  `Pendiente`, 0 resolutions, versions, decisions and audit rows (D.5).
- The database rejects each of these by itself: a second resolution for one
  request, a resolution without origin or with two origins, a duplicate
  resolution/year/session, a version year that differs from its session, a
  change to a session's year while versions reference it, an extraordinary
  session without topic, an inverted date range, and invented dates on
  `Por confirmar` sessions.

## Real runtime smoke (no overrides)

`uv run --locked alembic upgrade head` on the local development database
reported `0004_records (head)`. With `uvicorn app.main:app`, `/api/health`
answered 200, while `GET /api/cdh-sessions`, `GET /api/classification-requests`,
`GET /api/resolutions` and `POST /api/resolutions` answered **401
Autenticación requerida**. Without F01 there is no permissive path.
