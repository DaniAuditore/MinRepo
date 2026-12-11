# Handoff F02/F03: CDH sessions, classification, resolutions and periods

**Frente / responsable / fecha:** F02 (CU-16) + F03 (CU-04, 05, 06, 07) / Martín Zuñiga / 10-12-2026.

**Rama + SHA + PR:** `team/f02-f03-records`, created from `origin/feature/avance-02` at `c5ec9ff`. The SHA is the head of the branch that contains this file (`git log -1`). PR towards `feature/avance-02` still to be opened; the integrator merges it.

## CU completos (IDs)

**None are declared complete yet, pending F01.** CU-04, 05, 06 and 07 have every
RF/CP obligation implemented and tested: backend, server-side authorization
by role reloaded from PostgreSQL, persistence, atomic audit, UI, unit tests,
integration and BDD. What is missing is running them with F01's real
authentication. Today `current_account_id` denies everything with 401, and
tests replace only that dependency. They can be declared complete after the
F01 merge, once the full regression passes and the flow has been checked from
the UI with real login.

## CU parciales

- **CU-16:** CP-16-01..04 verified. Missing:
  - **CP-16-05**: counts of authorized certificates per item/position. This needs certification (CU-09/11) and the C/E/D fields (F05).
  - **CP-09-07** (RF-16.3): confirmed dates before certifying. Only the rule `dates_confirmed` is prepared, with a unit test; it does not prove that CU-09 exists.
  - CU-16 does not count towards the total.
- **Pregrado:** sees no resolution (`visible_sensitivities` returns `()`), because consultation of low-sensitivity records needs an assignment and that comes with F04 (tasks). Extend the policy, never as a permissive default.

## Pruebas

| Suite | Comando (`backend/`) | Resultado |
|---|---|---|
| Unit | `uv run --locked pytest tests/unit -q` | 101 passed, 0 failed, 0 skipped |
| Integration (real PostgreSQL 17.12) | `uv run --locked pytest tests/integration -q -rs` | 47 passed, 0 skipped |
| BDD | `uv run --locked pytest tests/bdd -q` | 23 passed (22 business + 1 infra) |
| Front | `npm run test -- --run` (`frontend/`) | 28 passed |

**Unit coverage (backend, unit tests only):**

| Scope | Lines | Branches |
|---|---|---|
| Total | 89.5% | 87.1% |
| `cdh_sessions` | 88.7% | 91.3% |
| `records` | 89.0% | 85.4% |
| `core` | 93.9% | 100% |

The SQL repositories are covered by integration only (justified scope exception).
Frontend: lines 95.81%, branches 88.41%. Detail in `evidence/coverage/f02-f03-records.md`.

## BDD

Five Spanish features with executable glue against API + PostgreSQL:

- `cu16_sesiones` (4)
- `cu04_solicitar_clasificacion` (4)
- `cu05_resolver_clasificacion` (7, including the official scenario `@CU05 @CT02` from Annex C word for word)
- `cu06_crear_resolucion` (3)
- `cu07_agregar_version` (4)

No scenarios are pending.

## Integración

Real PostgreSQL in an isolated database (`psmr_test`). Migration `head`/`base` per module. Covered:

- CT-02 with two concurrent transactions; the second wait is observed (5/5 repetitions).
- Rollback by forced failure, with no partial registration.
- Database-level invariants.

Smoke check without overrides: `alembic upgrade head` → `0004_records`; uvicorn answers 401 on every business route.

Hosted CI green on the 5 GREEN pushes. Detail in `evidence/integration/f02-f03-records.md`.

## TDD (RED → GREEN)

| Ciclo | RED | GREEN |
|---|---|---|
| CU-16 sesiones | `085fbe8` (46 failed) | `7007a5a` (64 passed) |
| CU-04 + CU-05 | `45f6abb` (63 failed) | `5085c87` (127 passed) |
| CU-06 + consulta mínima | `0b19ea0` (18 failed, 1 guard) | `8fbdc81` (146 passed) |
| CU-07 | `011f2d5` (19 failed, 2 guards) | `080b2e5` (167 passed) |
| Web | `c3b9222` (23 failed) | `84de1ff` (28 passed) |

`e797e01` adds HTTP-boundary unit tests after GREEN; it is not a TDD cycle. Observed reasons and commands: `evidence/tdd/f02-f03-records.md`. There was no REFACTOR commit because there was no concrete improvement to justify one.

## Lint, tipado y build

| Área | Resultado |
|---|---|
| Ruff | check and format clean |
| ESLint | clean |
| `tsc --noEmit` | clean |
| `vite build` | OK |

There is no Python type checker in the stack (debt inherited from F00).

## Contratos y migraciones añadidos

**Migrations (provisional, linear chain):**
- `0003_cdh_sessions` (down `0002_identity`)
- `0004_records` (down `0003_cdh_sessions`)

Only the integrator may re-parent them if F01 needs another revision first.

**Shared actor contract (`app/core/actor.py`):**
- `current_account_id() -> UUID` is the only authentication dependency of the business routers. F01 must replace its body with the cookie lookup from ADR 007.
- Services call `require_actor(store, id)`, which reloads role and `active` with `FOR SHARE` (`app/core/sql_actor.py`). This serializes with the `FOR UPDATE` that F01 uses when deactivating.

**Errors (`app/core/errors.py`):** `DomainError` → `{"detail": {"message", "fields"?}}` with status codes 401/403/404/409/422, as in ADR 007.

**Audit:** `app/core/audit.write_audit` writes to `audit_event` (from `0002`) inside the operation's transaction, with whitelisted `changes`.
- Actions: `cdh_session.created|updated`, `classification_request.submitted|resubmitted|approved|returned|rejected`, `resolution.created`, `resolution_version.created`.
- Reconcile with F01's helper if they create another one; do not duplicate the event log.

**IDs and states for F04/F05/F07:**
- Everything is UUID.
- `resolution_version.work_state` ∈ {`Editable`, `Pendiente de Validación`, `Certificada`}.
- `version_revision(version_id, number, content jsonb, author_id)` starts at revision 1. F05 extends `content` and writes new revisions; the `Version` entity is not duplicated.
- `resolution.locked` and `resolution.lifecycle` (`Activa`/`Inactiva`/`Fusionada`) are the blocking flags (RN-10).
- Consultation policy: `records.domain.visible_sensitivities(role)`.

**HTTP API:**
- `/api/cdh-sessions` (GET `?year=`, POST, PUT `/{id}`)
- `/api/classification-requests` (GET, POST, GET/PUT `/{id}`, POST `/{id}/decision`)
- `/api/resolutions` (GET, POST, GET `/{id}`, POST `/{id}/versions`)

Creations take `operation_key` (UUID, idempotent); updates take `expected_revision`.

## Dependencias y archivos compartidos

Touched minimally; the integrator reconciles:

| Archivo | Cambio |
|---|---|
| `backend/app/main.py` | routers + `DomainError` handler |
| `backend/app/core/database.py` | `get_engine` (one engine per process) |
| `backend/tests/conftest.py` | real DB fixtures from `tests/support/` |
| `frontend/src/app/App.tsx` | navigation by sections |
| `frontend/src/styles/shell.css` | form styles |

No lockfiles or dependencies were touched.

**Dependencies:**
- F01: authentication, and server-side enforcement of `Origin` + `X-PSMR-Request`. The client already sends the header on mutations.
- F04: Pregrado assignment, and suspension/blocking via tasks.

## Deuda técnica y riesgos

1. CU-04..07 cannot be operated from the UI until F01 is integrated: the server answers 401.
2. Pregrado visibility is pending F04.
3. CP-16-05 and CP-09-07 are pending (certification).
4. Local Node is 22.16 against the 24.14.1 pin. Hosted CI ran on 24.14.1 and passed.
5. `get_session` uses `FOR SHARE` on `cdh_session`. A concurrent session update waits for the approval; this is intended.
6. Sonar was not run by this front: the integrator runs it.
7. Pre-existing HTTPX deprecation warning in the TestClient.

## Proposed traceability update

The global matrix was not edited.

| CU | Tests | Estado propuesto |
|---|---|---|
| CU-04 | `test_records_rules`, `test_records_intake_service`, `test_records_intake`, BDD `cu04_*` | Implemented; complete after F01 |
| CU-05 | same + CT-02 concurrent + rollback, BDD `cu05_*` | Implemented; complete after F01 |
| CU-06 | `test_records_direct_service`, `test_records_direct`, BDD `cu06_*` | Implemented; complete after F01 |
| CU-07 | `test_records_period_service`, `test_records_period`, BDD `cu07_*` | Implemented; complete after F01 |
| CU-16 | `test_cdh_session_*`, `test_cdh_sessions`, BDD `cu16_*` | Partial (CP-16-05, CP-09-07) |

## Próxima acción exacta

Open a PR from `team/f02-f03-records` to `feature/avance-02` and coordinate with Nicolás:
- re-parenting `0003` after his migrations, if he adds any;
- replacing `current_account_id`;
- running the full regression plus a UI walkthrough with real login.

After that, mark CU-04..07 as complete in the matrix.
