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
