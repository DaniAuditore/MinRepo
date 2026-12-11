# Handoff F04/F06: tasks (CU-18) and task review/closure (CU-19)

**Frente / responsable / fecha:** F04 (CU-18, RF-02.3 hook) + F06 (CU-19) /
Esteban Massa / 10-12-2026. F05 (CU-08) not started.

**Rama + SHA + PR:** `team/f04-f06-work`, from `origin/feature/avance-02` at
`c5ec9ff`, with `origin/team/f02-f03-records` (`518eaab`) merged normally in
`48d7039`, then `origin/team/recovery-integration` (`c46ab3b`, F01 + records
with real sessions) merged in `28b01f3`. The SHA is the head of the branch
containing this file. Not pushed; no PR yet. The PR must go to
`feature/avance-02` **after** recovery-integration is merged there, or it will
carry those commits too.

## CU completos (IDs)

**None declared complete.** CU-18 and CU-19 have backend, server-side
authorization per role/object/current sensitivity, persistence, atomic audit,
unit tests, real-PostgreSQL integration, Spanish BDD and, since `9430d9b`,
F01's real sessions (`run_authorized`, ADR 007), verified end to end by
`tests/integration/test_authenticated_tasks.py` (login cookie, Origin and
`X-PSMR-Request`). Since `1f31e3f` both have a UI (section **Tareas**:
assignment form, list, detail with history, progress, report, approve/return,
own closure), checked by hand against the real API (see evidence). They meet
the AGENTS.md definition of done except the **traceability matrix rows**,
which are proposed below for the integrator to record; declare them complete
once recorded.

## CU parciales

| CU | Done | Pending |
|---|---|---|
| CU-18 | CP-18-01..04, CU-18 A1-A3, F1 (fields), F2 (stale revision), F3 (idempotent key), real login, assignable accounts, UI | matrix rows |
| CU-19 | CP-19-01..05, A1-A4; closure never certifies (V25 stays Editable), real login, UI | matrix rows |
| CU-02 (Nicolás) | Task side of CP-02-04: `suspend_open_tasks` hook | `identity.service.deactivate_account` does not call it yet; "guardado denegado" needs F05 save (CU-08) |

## Pruebas

| Suite | Command (`backend/`) | Result |
|---|---|---|
| Unit | `uv run --locked pytest tests/unit -q` | 171 passed, 0 failed, 0 skipped |
| Integration (PostgreSQL 17.12) | `uv run --locked pytest tests/integration -q -rs` | 81 passed, 0 skipped |
| BDD | `uv run --locked pytest tests/bdd -q` | 37 passed (12 of them F04/F06) |
| Frontend (`frontend/`) | `npx vitest run` | 38 passed (8 of them tasks) |

Unit coverage, unit tests only: `tasks` 87.9% lines / 89.0% branches; backend
total 83.8% / 79.1% (F01 code now counted). Frontend `TasksView.tsx` 97.1% /
88.1%. `tasks/repository.py` is integration-only (SQL). Detail in
`evidence/tdd/f04-f06-tasks.md`.

## BDD

`cu18_asignar_tareas.feature` (6) and `cu19_revisar_cerrar_tareas.feature` (6,
first scenario = official Annex C `@CU19 @CP19_01`). Glue drives the real API.

## Integración

Real PostgreSQL, isolated `psmr_test`. Covers: full CP-18/CP-19 flows over
HTTP; denials leave no rows or audit; DB checks (one typed object, return
needs observation); forced audit failure rolls the assignment back; stale
revision → 409; two concurrent reviews decide once; an assignment waiting on a
concurrent deactivation is rejected (5/5 runs); suspension keeps responsible
and progress.

## TDD

| Cycle | RED | GREEN |
|---|---|---|
| CU-18 + RF-02.3 hook | `86e1070` (57 failed) | `d49221c` (57 passed) |
| CU-19 | `c57e62d` (34 failed) | `cafcf61` (34 passed) |
| CU-18 assignable accounts (RF-18.1) | `9adcbdf` (2 failed) | `29ca014` (2 passed) |
| Task UI (CU-18/CU-19) | `3180522` (8 failed) | `1f31e3f` (8 passed); REFACTOR `9b49c3a` |

`73da1a9` adds HTTP-boundary unit tests after GREEN (not a cycle).

## Lint, tipado y build

Ruff check and format clean. No Python type checker in the stack (F00 debt).
Frontend: eslint, `tsc --noEmit` and `vite build` clean (local Node 26.7.0;
the pinned 24.14.1 was not used).

## Contratos y migraciones añadidos

**Migration:** `0006_tasks` (down `0005_integrate_identity_records`), single
head. Renamed from the unpublished `0005_tasks` when integrating. Checked:
empty DB → head, down to `0005_integrate_identity_records` (4 task tables
dropped), up again, down to base. Tables `task`, `task_assignment`,
`task_status_change`, `task_progress`.

**HTTP API** (all require the authenticated account):
- `POST /api/tasks` `{operation_key, title, description, priority, assignee_id, object_type, object_id, due_date?}` → 201, or 200 on replay.
- `GET /api/tasks`; `GET /api/tasks/{id}` (with assignment, status and progress history).
- `POST /api/tasks/{id}/progress` `{expected_revision, note}`.
- `POST /api/tasks/{id}/completion-report` `{expected_revision}`.
- `POST /api/tasks/{id}/review` `{expected_revision, decision: aprobar|devolver, observation?}`.
- `POST /api/tasks/{id}/close` `{expected_revision}`.

**For F01 (Nicolás):** `app.tasks.repository.suspend_open_tasks(connection,
account_id, actor_id) -> list[UUID]`. Call it inside the deactivation
transaction **after** locking the account `FOR UPDATE`. It suspends En curso and
Pendiente de revisión tasks, writes `task.suspended` audit, and keeps the
responsible and progress. Assignment creation locks the responsible
`FOR SHARE`, so it waits for a concurrent deactivation and then rejects it.

**For F05 (CU-08, me) and F07 (Joaquín):** an *active task* for editing is a
row with `object_type = 'version'`, `version_id = <version>`,
`assignee_id = <actor>` and `status = 'En curso'`. Suspended, completed or
pending-review tasks never enable editing. Audit actions: `task.created`,
`task.progress_reported`, `task.completion_reported`, `task.closed`,
`task.returned` (reason = observation), `task.suspended`.

**Task states:** En curso, Pendiente de revisión, Completada, Suspendida.

## Decisiones tomadas (no explícitas en el SRS; revisar)

1. Priority values `alta|media|baja` (the SRS only shows "alta" in F-T).
2. Dirección does **not** review practicante work: CU-19 lists Funcionario as
   reviewer and Dirección only "en tareas propias". Any active Funcionario may
   review any practicante task.
3. Task visibility: Dirección all; responsible and assigner; funcionarios also
   see practicante tasks. Always filtered by the object's **current**
   sensitivity (2.3).
4. Pregrado is compatible only with low-sensitivity objects; ACADE low/medium.
5. An object on a locked or inactive resolution accepts no new task (409).

## Dependencias y archivos compartidos

| File | Change |
|---|---|
| `backend/app/main.py` | `tasks_router` registered (auto-merged with identity router) |
| `frontend/src/app/App.tsx` | `Tareas` added to the navigation; `BusinessViews` receives the current account |

No lockfiles or dependencies touched. Depends on F01 (auth, deactivation
calling the hook) and Martín's F03 tables. **Pending with Martín:**
`records.domain.visible_sensitivities("Pregrado")` returns `()`; Pregrado
should see low resolutions it has a task on. The task data now exists; the
records policy must be extended in his module, not permissively.

## Deuda técnica y riesgos

1. The task UI is checked by component tests and by hand; there is no
   browser-automated end-to-end test in the stack.
2. Reclassification (RN-09) does not yet suspend incompatible tasks; the
   current sensitivity already hides them.
3. `PytestUnknownMarkWarning` for BDD tags (pre-existing pattern).
4. Local Node 26.7.0 vs pinned 24.14.1: frontend checks ran on 26.7.0.
5. Merging recovery-integration auto-merged `main.py`; the identity, records
   and tasks routers are all registered.

## Próxima acción exacta

1. Integrator: record the proposed matrix rows below.
2. Agree with Nicolás/Daniel that `deactivate_account` calls
   `suspend_open_tasks` in its transaction, with a joint CP-02-04 test.
3. Start F05 (CU-08) using the active-task contract above.
4. Open the PR after recovery-integration is merged into `feature/avance-02`.

## Filas propuestas para la matriz (no editadas en la matriz global)

| CU | RF | CP | Unit | Integration | BDD | UI |
|---|---|---|---|---|---|---|
| CU-18 | RF-18 (18.1 candidates) | CP-18-01..04 | `test_task_rules.py`, `test_task_service.py`, `test_task_http_boundary.py` | `test_tasks.py`, `test_authenticated_tasks.py` | `cu18_asignar_tareas.feature` | `frontend/tests/TasksView.test.tsx` |
| CU-19 | RF-19 | CP-19-01..05 | `test_task_review_rules.py`, `test_task_review_service.py` | `test_task_review.py`, `test_authenticated_tasks.py` | `cu19_revisar_cerrar_tareas.feature` | `frontend/tests/TasksView.test.tsx` |
| CU-02 (CP-02-04, task side) | RF-02.3 | CP-02-04 | `test_task_service.py` | `test_tasks.py` (suspension hook) | — | — |
