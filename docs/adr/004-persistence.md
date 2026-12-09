# 004 — PostgreSQL and versioned schema

**Context:** uniqueness, concurrent edits, audit and certification require durable consistency.

**Decision:** PostgreSQL, Alembic revisions, synchronous parameterized SQLAlchemy operations and explicit transactions. Use a separate disposable PostgreSQL database for tests; establish no speculative business schema.

**Alternative:** SQLite-only integration or browser storage can conceal differences in locking, constraints and transaction behavior.

**Consequence:** full integration requires a running PostgreSQL instance. A missing database is not an integration pass.
