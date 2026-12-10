# F01 — identity and audit storage

RF-01, RF-02, RF-23 foundations; schema proof is not a completed CU. Local Compose project `psmr-f01-84cb5cb`, dedicated tmpfs test database, loopback port 55432. No development database or credentials in this evidence.

| Stage | Command from `backend/` | Observed result |
|---|---|---|
| F00 precondition | `.venv/Scripts/python -m pytest -q tests/integration/test_migration.py` | 1 passed on isolated PostgreSQL |
| RED | `.venv/Scripts/python -m pytest -q tests/integration/test_migration.py --tb=short` | 1 passed, 1 failed: head contained only `alembic_version`; missing `account`, `auth_session`, `audit_event`. Connection and F00 migration succeeded. |
