# Handoff F04/F06: tasks (CU-18) and task review/closure (CU-19)

**Frente / responsable / fecha:** F04 (CU-18, RF-02.3 hook) + F06 (CU-19) /
Esteban Massa / 10-12-2026. F05 (CU-08) not started.

**Rama + SHA + PR:** `team/f04-f06-work`, from `origin/feature/avance-02` at
`c5ec9ff`, with `origin/team/f02-f03-records` (`518eaab`) merged normally in
`48d7039`. The SHA is the head of the branch containing this file. Not pushed;
no PR yet. The PR must go to `feature/avance-02` **after** Martín's PR, or it
will carry his commits too.

## CU completos (IDs)

**None declared complete.** CU-18 and CU-19 have backend, server-side
authorization per role/object/current sensitivity, persistence, atomic audit,
unit tests, real-PostgreSQL integration and Spanish BDD. Missing for both:

1. **UI** (task list, assignment form, progress, report/review/close actions).
2. Running with F01's real authentication (today `current_account_id` denies
   everything with 401; tests inject only the account id, as in F02/F03).

## CU parciales

| CU | Done | Pending |
|---|---|---|
| CU-18 | CP-18-01..04, CU-18 A1-A3, F1 (fields), F2 (stale revision), F3 (idempotent key) | UI; F01 auth |
| CU-19 | CP-19-01..05, A1-A4; closure never certifies (V25 stays Editable) | UI; F01 auth |
| CU-02 (Nicolás) | Task side of CP-02-04: `suspend_open_tasks` hook | F01 deactivation must call it; "guardado denegado" needs F05 save (CU-08) |

## Pruebas

| Suite | Command (`backend/`) | Result |
|---|---|---|
| Unit | `uv run --locked pytest tests/unit -q` | 161 passed, 0 failed, 0 skipped |
| Integration (PostgreSQL 17.12) | `uv run --locked pytest tests/integration -q -rs` | 70 passed, 0 skipped |
| BDD | `uv run --locked pytest tests/bdd -q` | 35 passed (12 of them F04/F06) |

Unit coverage, unit tests only: `tasks` 88.5% lines / 88.8% branches; backend
total 89.2% / 87.6%. `tasks/repository.py` is integration-only (SQL). Detail in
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

`73da1a9` adds HTTP-boundary unit tests after GREEN (not a cycle). No REFACTOR.

## Lint, tipado y build

Ruff check and format clean. No Python type checker in the stack (F00 debt).
Frontend untouched.

## Contratos y migraciones añadidos

**Migration:** `0005_tasks` (down `0004_records`), provisional. Tables `task`,
`task_assignment`, `task_status_change`, `task_progress`.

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
| `backend/app/main.py` | `tasks_router` registered |

No lockfiles or dependencies touched. Depends on F01 (auth, deactivation
calling the hook) and Martín's F03 tables. **Pending with Martín:**
`records.domain.visible_sensitivities("Pregrado")` returns `()`; Pregrado
should see low resolutions it has a task on. The task data now exists; the
records policy must be extended in his module, not permissively.

## Deuda técnica y riesgos

1. No UI yet for CU-18/CU-19.
2. Reclassification (RN-09) does not yet suspend incompatible tasks; the
   current sensitivity already hides them.
3. `PytestUnknownMarkWarning` for BDD tags (pre-existing pattern).
4. Local Node 26.7.0 vs pinned 24.14.1 (frontend not run yet here).

## Próxima acción exacta

1. Build the task UI (list, assignment, progress, report/review/close) with
   RED/GREEN frontend tests.
2. Start F05 (CU-08) using the active-task contract above.
3. Open the PR after Martín's PR is merged, then coordinate the hook with Nicolás.
