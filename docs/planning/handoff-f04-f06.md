# Handoff F04/F05/F06: tasks (CU-18), version editing (CU-08), task review/closure (CU-19)

**Frente / responsable / fecha:** F04 (CU-18, RF-02.3 hook) + F05 (CU-08) +
F06 (CU-19) / Esteban Massa / 10-12-2026. F05 evidence:
`evidence/tdd/f05-version-editing.md`.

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
| CU-08 | CP-08-01..06, A1-A5, F1 (fields, RN-07), F2 (permission, stale revision), F3 (idempotent key), RN-10, Annex C @CT01, CT-07, real login, UI | matrix rows; CT-04 needs certification (CU-11) |
| CU-02 (Nicolás) | Task side of CP-02-04: `suspend_open_tasks` hook; a suspended task denies the CU-08 save (`test_cp_02_04_suspended_task_denies_saving`) | `identity.service.deactivate_account` does not call the hook yet |

## Pruebas

| Suite | Command (`backend/`) | Result |
|---|---|---|
| Unit | `uv run --locked pytest tests/unit -q` | 207 passed, 0 failed, 0 skipped |
| Integration (PostgreSQL 17.12) | `uv run --locked pytest tests/integration -q -rs` | 102 passed, 0 skipped |
| BDD | `uv run --locked pytest tests/bdd -q` | 44 passed (12 F04/F06, 7 CU-08) |
| Frontend (`frontend/`) | `npx vitest run` | 48 passed (8 tasks, 10 CU-08) |

Unit coverage, unit tests only: `tasks` 87.9% lines / 89.0% branches;
`versions` 86.6% / 90.9%; backend total 84.3% / 81.2%. Frontend `TasksView.tsx` 97.1% /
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
| CU-08 backend | `762a08c` (36 unit, 18 integration, 7 BDD failed) | `b4d03cd` (62 passed) |
| CU-08 UI | `1a446db` (10 failed) | `b22ec63` (10 passed) |

`4262bfa` verifies CU-08 through the real login boundary (not a cycle).

`73da1a9` adds HTTP-boundary unit tests after GREEN (not a cycle).

## Lint, tipado y build

Ruff check and format clean. No Python type checker in the stack (F00 debt).
Frontend: eslint, `tsc --noEmit` and `vite build` clean (local Node 26.7.0;
the pinned 24.14.1 was not used).

## Contratos y migraciones añadidos

**Migration:** `0007_version_editing` (down `0006_tasks`), single head: adds
`version_revision.operation_key` (unique, null for revision 1), `tag`
(case-insensitive unique name), `version_revision_tag`, and a trigger that
rejects UPDATE/DELETE on `version_revision` and `version_revision_tag`
(revisions are append-only). **Touches Martín's `version_revision` table**
(new nullable column and trigger); nothing in the code updated revisions.
Checked down to `0006_tasks` and up again.

`0006_tasks` (down `0005_integrate_identity_records`). Renamed from the unpublished `0005_tasks` when integrating. Checked:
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

**CU-08 HTTP API** (authenticated; mutations need Origin + `X-PSMR-Request`):
- `GET /api/versions/{id}` → current revision (content, tags, author), history, `editable_by_me` (computed by the server).
- `GET /api/versions/{id}/revisions/{n}` → an earlier revision.
- `PUT /api/versions/{id}/content` `{operation_key, expected_revision, content, tag_ids}` → 200 (also on replay); 403 without an own En curso task; 409 not Editable, inactive/locked resolution or stale revision; 422 fields.
- `GET /api/tags`; `POST /api/tags` `{name}` → 201, Dirección only; 409 duplicate.
- Ficha keys (`content`): estado, resumen, periodicidad, chile_core_group, composicion_core_group, copatrocinio, nomenclatura_adoptada, borrador, adopcion, voto, voto_motivo, dialogo.
- Audit: `version.revision_saved` (changes: revision, fields, tags), `tag.created`.

**For F07 (Joaquín, CU-09/11):** submission should fix a revision number of
`version_revision`; the work state stays in `resolution_version.work_state`
and CU-08 only saves while it is `Editable`. Certification must reference a
revision, never copy-and-update it (revisions are immutable).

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
6. CU-08 edits the period ficha only; name and item belong to the resolution
   header (classification) and are not edited here.
7. Adoption values `Votación|Consenso`; vote `A favor|En contra|Abstención|No
   aplica` (RN-07). A vote sent without Votación is withdrawn (stored null),
   not rejected, following "Consenso retira voto actual"; No aplica needs a
   reason and a reason without No aplica is rejected.
8. Every ficha field is optional while Editable (3.2.27 allows incomplete
   progress); completeness is checked when submitting (CU-09, F07).
9. Read access to a version follows consultation scope (2.3); Pregrado reads
   only with an open task on it. Editing needs the account's own **En curso**
   task; Pendiente de revisión does not enable editing.
10. A conflict keeps the user's proposal on screen and offers to load the
   current version; it never merges automatically.

## Dependencias y archivos compartidos

| File | Change |
|---|---|
| `backend/app/main.py` | `tasks_router` registered (auto-merged with identity router) |
| `frontend/src/app/App.tsx` | `Tareas` and `Etiquetas` added to the navigation; `BusinessViews` receives the current account |
| `backend/app/main.py` (again) | `versions_router` registered |
| `backend/migrations/versions/0007_version_editing.py` | alters Martín's `version_revision` (see contracts) |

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
3. F05 done pending matrix rows; CT-04 (certified content unchanged while
   editing) becomes testable once CU-11 certifies.
4. Open the PR after recovery-integration is merged into `feature/avance-02`.

## Filas propuestas para la matriz (no editadas en la matriz global)

| CU | RF | CP | Unit | Integration | BDD | UI |
|---|---|---|---|---|---|---|
| CU-18 | RF-18 (18.1 candidates) | CP-18-01..04 | `test_task_rules.py`, `test_task_service.py`, `test_task_http_boundary.py` | `test_tasks.py`, `test_authenticated_tasks.py` | `cu18_asignar_tareas.feature` | `frontend/tests/TasksView.test.tsx` |
| CU-19 | RF-19 | CP-19-01..05 | `test_task_review_rules.py`, `test_task_review_service.py` | `test_task_review.py`, `test_authenticated_tasks.py` | `cu19_revisar_cerrar_tareas.feature` | `frontend/tests/TasksView.test.tsx` |
| CU-08 | RF-08 | CP-08-01..06; CT-01, CT-07 | `test_version_rules.py`, `test_version_service.py` | `test_version_editing.py`, `test_authenticated_version_editing.py` | `cu08_editar_version.feature` | `frontend/tests/VersionEditor.test.tsx` |
| CU-02 (CP-02-04, task side) | RF-02.3 | CP-02-04 | `test_task_service.py`, `test_version_service.py` | `test_tasks.py` (suspension hook), `test_version_editing.py` (save denied) | — | — |
