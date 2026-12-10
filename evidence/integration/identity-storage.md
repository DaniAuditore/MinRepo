# F01 — identity and audit storage

RF-01, RF-02, RF-23 foundations; schema proof is not a completed CU. Local Compose project `psmr-f01-84cb5cb`, dedicated tmpfs test database, loopback port 55432. No development database or credentials in this evidence.

| Stage | Command from `backend/` | Observed result |
|---|---|---|
| F00 precondition | `.venv/Scripts/python -m pytest -q tests/integration/test_migration.py` | 1 passed on isolated PostgreSQL |
| RED | `.venv/Scripts/python -m pytest -q tests/integration/test_migration.py --tb=short` | 1 passed, 1 failed: head contained only `alembic_version`; missing `account`, `auth_session`, `audit_event`. Connection and F00 migration succeeded. |
| GREEN | Same command with revision `0002_identity` | 2 passed: actual upgrade, valid insert, invalid role and duplicate identifier rejected, downgrade to the F00 revision |
| Regression | `.venv/Scripts/python -m pytest -q --tb=short` and `.venv/Scripts/ruff check app tests migrations` | 16 passed (1 pre-existing test client deprecation warning); lint passed |

RED commit `5b7bb66`. The database changes above were exercised in a rollback-isolated test transaction; no development migration or account was provisioned. No business session, concurrency or audit-atomicity proof yet. No separate refactor was needed.
