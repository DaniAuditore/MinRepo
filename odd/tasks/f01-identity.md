# F01 — Identity and security
Feature branch `feature/avance-02`, base `efacc928`. Local RED/GREEN work units; subsequent commits may be pushed only to `origin/feature/avance-02` with its linked Git identity. No PR, merge, history rewrite or private source publication. Forecast >400 authored lines across security, persistence, client and verification.
Runners: Pytest, Pytest-BDD, isolated PostgreSQL, Vitest, lint/build and local Sonar. Observe and commit RED before the corresponding GREEN.

## Specs

- S1: “Resuelve el bloqueo documental de F00 sin repetir su implementación.” Verify the 99-page SRS and rubric; update existing references, not the private sources.
- S2: “Implementar sesiones revocables del lado servidor.” RF-01, CP-01-01–03. Current account/role, Argon2id, secure cookies, CSRF, expiry, logout and denial; safe explicit bootstrap.
- S3: “La protección de la última Dirección activa debe ser segura frente a operaciones concurrentes.” RF-02, CP-02-01–04; provision/list/deactivate, preserve authorship, deny unauthorized actors. RF-02.3 and CP-02-04 depend on F04.
- S4: “Los eventos de negocio exitosos deben persistirse en la misma transacción que la operación que los origina.” Audit without secrets, rollback proof; no CU-23 query UI/API.
- S5: “Utilizar el backend real como autoridad.” Login, navigation, logout, current user, Dirección-only account list/create/deactivation with confirmation, errors and loading.
- S6: “Implementar glue real mediante Pytest-BDD.” Spanish scenarios, actual isolated PostgreSQL, technical tests distinct from official CP. No fictitious task suspension.
- S7: “No reducir artificialmente las fuentes analizadas.” Restrict scanner access, use F00 comparison, distinguish unit line/branch, overall/new code, duplication, ratings and gate. Independent security, concurrency and evidence verification.
- S8: “No comenzar F02 automáticamente.” Report observed results and pending obligations; preserve `.atl/` and global configuration. The later authorization in L5 permits publishing future F01 commits to the same feature branch only.

## Tasks

- T1 S1,S8 | inline, read-only source and repository mapping delegated | checked | 84cb5cb
- T2 S2–S4 | inline design, independent design challenge for transaction/security premise | design recorded in ADR 007; behavioral proof pending | see Git history for ADR 007
- T3 S2,S4,S6 | identity schema, bootstrap and session/API TDD | inline; RED before GREEN | active, storage only | RED 5b7bb66, GREEN 25cebf9
- T4 S3,S4,S6 | accounts, scope and concurrent deactivation | inline; RED before GREEN | planned | —
- T5 S5,S6 | frontend workflows and component checks | inline after API contract | planned | —
- T6 S6,S7 | real BDD, regression, scanner scope and quality measures | inline with independent verification of persistent data, security, concurrency and delivery environment | planned | —
- T7 S1–S8 | evidence reconciliation and status | inline | planned | —

## Log

- L1: User specification “PSMR — FASE 01: Identity & Security”, sections 1–20, and preceding orchestration instructions in the initiating request. “Ejecuta exclusivamente el cierre documental pendiente de F00 y la implementación de F01.”
- L2: 2026-12-10 — “continua”. Rechecked branch/base and protected unrelated changes. A local copy of each required source exists. Physical PDF page count 99; reviewed revision history, RF-01/02 and CP cross-references. Initial Docker check: local Desktop engine pipe unavailable (environment, not RED).
- L3: Source reconciliation checked: both originals ignored; eleven cited CU rows; `git diff --check` clean. Assessment of `84cb5cb`: medium, under_budget, no review due. Local Docker Desktop started, server 29.2.1; no database migration or test result implied.
- L4: Isolated PostgreSQL storage cycle: original migration passed; new schema assertion failed as expected at RED; GREEN passed both migration checks and all 16 backend tests. Risk item 2. Native assessment high; independent storage verification outstanding. Design challenge clarified account-before-session locking, post-wait clock, post-commit cookie and audit semantics. This is design evidence only.
- L5: “autorizo a publicar los proximos commits, la cuenta de git es la misma que haz estado usando siempre y esta enlazada”. This applies prospectively; it does not identify the author of the earlier tracking-ref update to `25cebf9`. Private sources remain excluded.
- L6: Storage at `25cebf9` independently verified on isolated PostgreSQL. Native review approved and acknowledged, lineage `review-228d197cad6da2e4`; no blocking correction. Preserve the independent boundary probes as regression tests. A downgrade removes data; schema reversibility is not backup/restore.
- L7: Regression tests committed at `6a6235f`: four migration tests and 18 backend tests passed. Native assessment medium, under_budget. Working login, account administration, app-level audit and F01 UI/BDD are still unverified.
