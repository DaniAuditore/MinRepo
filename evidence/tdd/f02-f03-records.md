# F02/F03 TDD evidence: CDH sessions and classification/records

Branch `team/f02-f03-records`, base `origin/feature/avance-02` at `c5ec9ff`.
Isolated PostgreSQL 17.12 (`psmr_test`, Compose project `psmr-martin`, tmpfs).
Python 3.12 from `uv.lock`. Credentials are local and synthetic; not recorded.
Commands run from `backend/` with `TEST_DATABASE_URL` exported to the process.
Each RED commit contains only tests plus signatures that raise
`NotImplementedError`; the matching GREEN commit records the observed result.

## Cycle 1: CU-16 sessions (CP-16-01..04)

RED `085fbe8`:

```text
uv run --locked pytest tests/unit/test_cdh_session_rules.py \
  tests/unit/test_cdh_session_service.py tests/integration/test_cdh_sessions.py \
  tests/bdd/steps/test_cu16_sesiones.py -q
46 failed in 2.53s
```

Failure reasons: `NotImplementedError` (rules/service), HTTP 404 for
`/api/cdh-sessions`, and `relation "cdh_session" does not exist`. This was the expected missing
behaviour, not a broken environment (the 18 pre-existing tests passed before
the cycle).

GREEN (commit after RED, this file's first revision):

```text
uv run --locked pytest -q
64 passed in 1.70s        # 18 pre-existing + 46 new
uv run --locked ruff check .   -> All checks passed!
```

CP-16-05 (certified counts) and CP-09-07 (confirmed dates before certifying)
are **not** verified: certification (CU-09/CU-11) does not exist. `dates_confirmed`
prepares RF-16.3 as a unit-tested rule only. CU-16 stays **partial**.

## Cycle 2: CU-04 requests and CU-05 decisions (CP-04-01..04, CP-05-01..06, CT-02)

RED `45f6abb`:

```text
uv run --locked pytest tests/unit/test_records_rules.py \
  tests/unit/test_records_intake_service.py tests/integration/test_records_intake.py \
  tests/bdd/steps/test_cu04_solicitar_clasificacion.py \
  tests/bdd/steps/test_cu05_resolver_clasificacion.py -q
63 failed in 2.58s
```

Dominant failure reasons: 37 `NotImplementedError`, HTTP 404 for the
`/api/classification-requests` routes, and missing F03 tables.

GREEN:

```text
uv run --locked pytest tests/unit -q          -> 77 passed
uv run --locked pytest -q                     -> 127 passed in 3.60s
uv run --locked pytest tests/integration/test_records_intake.py -k "concurrent or failure"
                                              -> 2 passed (repeated 5 times, 5/5)
```

- CT-02 concurrency uses two independent PostgreSQL transactions: the test
  waits until `pg_stat_activity` shows the second approval blocked on the row
  lock, commits the first, then checks: one resolution, one version, one
  decision, second result `replayed`.
- Atomicity: a forced failure while auditing the version makes the HTTP call
  return 500. Afterwards the request is still `Pendiente` and there are 0
  resolutions, versions, decisions and audit events.
- BDD includes the official Annex C scenario `@CU05 @CT02` word for word (p. 86).

## Cycle 3: CU-06 direct creation and minimal consultation (CP-06-01..03)

RED `0b19ea0`:

```text
uv run --locked pytest tests/unit/test_records_direct_service.py \
  tests/integration/test_records_direct.py tests/bdd/steps/test_cu06_crear_resolucion.py -q
18 failed, 1 passed in 1.49s
```

Failure reasons: 10 `NotImplementedError`, HTTP 404 on `/api/resolutions`.
The one passing test was the single-origin database constraint that `0004`
already enforces (it guards against regressions; it was not a RED target).

GREEN: first run 1 failed, 145 passed. A nonexistent session also reported a
spurious missing `year`. After fixing that: `uv run --locked pytest -q` -> **146 passed in 4.35s**.

The resolution list is filtered in the SQL query by the sensitivities the role
may consult (Dirección/Funcionario all, ACADE low/medium). Pregrado gets
nothing until F04 provides assignments. This minimal consultation does **not**
complete CU-03.

## Cycle 4: CU-07 period versions (CP-07-01..04)

RED `011f2d5`:

```text
uv run --locked pytest tests/unit/test_records_period_service.py \
  tests/integration/test_records_period.py tests/bdd/steps/test_cu07_agregar_version.py -q
19 failed, 2 passed in 1.88s
```

Failure reasons: 10 `NotImplementedError` and HTTP 404 on
`/api/resolutions/{id}/versions`. The two passing tests are database guards
already enforced by `0004`/`0003`: unique resolution/year/session, a year
coherent with its session, and no session year change while versions
reference it.

GREEN: `uv run --locked pytest -q` -> **167 passed in 5.12s**. The resolution
row is locked (`FOR UPDATE`) before the blocked check and the insert. A
duplicate period resolves through the unique constraint
(`ON CONFLICT ... DO NOTHING`) and the API answers 409. Earlier versions and
their first revisions stay byte-for-byte identical (row snapshot comparison).

## Cycle 5: Web views for CU-16/04/05/06/07

RED `c3b9222`:

```text
cd frontend && npm run test -- --run
Test Files 5 failed | 1 passed (6); Tests 23 failed | 5 passed (28)
```

The stubs rendered `Pendiente` and `api()` threw `Not implemented`. The 5
pre-existing health tests passed.

GREEN (Node 22.16 locally; the repository pins 24.14.1, so CI remains the
reference):

```text
npm run test -- --run   -> Test Files 6 passed; Tests 28 passed
npm run lint            -> no findings
npm run typecheck       -> no errors
npm run build           -> built (index 239.10 kB, gzip 74.39 kB)
npm run coverage        -> All files: statements 95.26%, branches 88.41%, lines 95.81%
```

One intermediate failure: the success notice repeated the session label, which
made `findByText` ambiguous. The notice text was changed; the test was not.
Component tests stub only `fetch` and assert what the UI sends: operation keys,
expected revisions, no role field, and the application header on mutations.
They also check that form data survives a rejection. Authorization is always
the server reply.
