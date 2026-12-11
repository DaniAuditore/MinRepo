# F04/F06 TDD evidence: task assignment, progress, review and closure

Branch `team/f04-f06-work`, created from `origin/feature/avance-02` at `c5ec9ff`,
with `origin/team/f02-f03-records` (`518eaab`) merged normally in `48d7039`
because tasks reference Martín's resolution/version/session tables.
Isolated PostgreSQL 17.12 (`psmr_test`, Compose project `psmr-f04`, tmpfs).
Python 3.12 from `uv.lock`. Credentials are local and synthetic; not recorded.
Commands run from `backend/` with `TEST_DATABASE_URL` exported to the process.
Baseline before the cycles: 101 unit, 47 integration, 23 BDD passed.
Each RED commit holds tests plus signatures raising `NotImplementedError`.

## Cycle 1: CU-18 assign and follow tasks (CP-18-01..04) + RF-02.3 hook

RED `86e1070`:

```text
uv run --locked pytest tests/unit/test_task_rules.py tests/unit/test_task_service.py \
  tests/integration/test_tasks.py tests/bdd/steps/test_cu18_asignar_tareas.py -q
57 failed in 6.35s
```

Failure reasons, grouped: `NotImplementedError` in `app/tasks/domain.py` and
`app/tasks/service.py` (31), HTTP 404 on `/api/tasks` and its consequences
(`KeyError: 'id'` after a 404 create), the forced-audit test not raising, and
the concurrency test not observing a lock wait. No environment failure.

GREEN `d49221c`:

```text
same command                      -> 57 passed in 1.20s
uv run --locked pytest tests/unit -> 137 passed
uv run --locked pytest tests/integration -q -rs -> 62 passed, 0 skipped
uv run --locked pytest tests/bdd  -> 29 passed
uv run --locked ruff check . / ruff format --check . -> clean
uv run --locked alembic heads     -> 0005_tasks (head)
```

The concurrency regression (`test_assignment_waits_for_concurrent_deactivation_and_is_rejected`)
passed 5/5 repetitions. It observes the waiting backend in `pg_stat_activity`
instead of sleeping, then checks that the assignment is rejected (422) once the
deactivation commits.

## Cycle 2: CU-19 review and close tasks (CP-19-01..05)

RED `c57e62d`:

```text
uv run --locked pytest tests/unit/test_task_review_rules.py \
  tests/unit/test_task_review_service.py tests/integration/test_task_review.py \
  tests/bdd/steps/test_cu19_revisar_cerrar_tareas.py -q
34 failed in 0.87s
```

Failure reasons: `NotImplementedError` (20) and HTTP 404 on
`/completion-report`, `/review` and `/close` (14). The same commit moved two
CU-18 steps to `tests/bdd/steps/task_steps.py`; CU-18 BDD still 6 passed.

GREEN `cafcf61`:

```text
same command                      -> 34 passed in 0.99s
uv run --locked pytest tests/unit -> 157 passed
uv run --locked pytest tests/integration -q -rs -> 70 passed, 0 skipped
uv run --locked pytest tests/bdd  -> 35 passed
ruff check / format               -> clean
```

No REFACTOR commit: no concrete improvement justified one. `73da1a9` adds
HTTP-boundary unit tests after GREEN; it is not a TDD cycle.

## Cycle 3: CU-18 assignable accounts and responsible identifier (RF-18.1)

The assignment form needs the accounts the actor may assign, and the task
views need a readable responsible (the UUID alone is not usable).

- RED `9adcbdf`: `assignable_accounts` raising `NotImplementedError`, fakes and
  tests (unit + integration).

```text
uv run --locked pytest tests/unit/test_task_service.py tests/integration/test_tasks.py -q
2 failed, 31 passed
  app/tasks/service.py:174: NotImplementedError
  tests/integration/test_tasks.py:367: assert 422 == 200
    (/api/tasks/candidates not routed: falls into /api/tasks/{task_id})
```

- GREEN `29ca014`: `GET /api/tasks/candidates` (id, identifier, role only;
  Dirección all active accounts, Funcionario self and practicantes,
  practicantes 403) declared before `/api/tasks/{task_id}`;
  `assignee_identifier` in task views.

```text
same command                         -> 2 passed
uv run --locked pytest tests/unit    -> 171 passed
uv run --locked pytest tests/integration -q -rs -> 81 passed, 0 skipped
uv run --locked pytest tests/bdd     -> 37 passed
ruff check / format                  -> clean
```

## Cycle 4: task UI for CU-18 and CU-19 (frontend)

Component tests with the network stubbed (`tests/support/fetch.ts`); every
permission and state decision comes from the server reply.

- RED `3180522`: `tests/TasksView.test.tsx` (CP-18-01 missing title then
  success with the same operation key, CP-18-02 server denial, CP-18-03
  practicante without assignment form plus progress, CP-19-01 report and
  approval, CP-19-03/04 return needs observation, CP-19-05 own closure with a
  409 shown and retried, navigation to Tareas), typed client
  `src/api/tasks.ts` and an empty `TasksView`.

```text
cd frontend && npx vitest run tests/TasksView.test.tsx
8 failed: Unable to find role="form" name "Asignar tarea" / task buttons
```

- GREEN `1f31e3f`: `src/features/tasks/TasksView.tsx`, `Tareas` in
  `src/app/App.tsx`.

```text
npx vitest run     -> 38 passed (8 new)
npm run lint       -> clean
npm run typecheck  -> clean (fixtures typed with the client types)
npm run build      -> built
```

- REFACTOR `9b49c3a`: hide the empty actions group on tasks with no
  applicable action (seen in the browser check). 38 passed, lint and tsc clean.

Frontend unit coverage (`npm run coverage`): `TasksView.tsx` 97.08% lines /
88.13% branches; frontend total 94.46% lines / 83.52% branches.

### Browser check against the real API (not automated evidence)

Local Uvicorn + Vite (`PSMR_TRUSTED_ORIGIN=http://127.0.0.1:5173`,
`PSMR_ALLOW_LOOPBACK_HTTP=1`), development database of Compose project
`psmr-f04`, synthetic accounts D1/F1/A1/P1 and RB/V25 created through the API.

1. F1: candidates A1/F1/P1 (not D1/D2), objects RB and V25.
2. F1 without title → "El título es obligatorio", form kept; with title →
   "Completar ficha 2025 · A1 · En curso".
3. A1: no assignment form; progress note; report → Pendiente de revisión.
4. F1: return without observation → 422 shown, state unchanged; with
   observation → En curso, observation in the history.
5. F1: own task on RB → only "Cerrar tarea" (no "Reportar término") →
   Completada.
6. `audit_event`: task.created 2, task.progress_reported 1,
   task.completion_reported 1, task.returned 1, task.closed 1.

Console: only the expected 401 of `/api/auth/me` before login and the two
422 provoked above.

## Unit coverage (unit tests only, README command from the repository root)

```text
uv run --project backend --locked pytest backend/tests/unit --cov=backend/app \
  --cov-config=backend/pyproject.toml --cov-branch --cov-report=term-missing
171 passed
```

| Scope | Lines | Branches |
|---|---|---|
| `tasks` (module) | 401/456 = 87.9% | 73/82 = 89.0% |
| `tasks/domain.py` | 100% | 100% |
| `tasks/service.py` | 99% | 35/36 |
| `tasks/api.py` | 94% | 100% |
| `tasks/repository.py` | 35% | n/a |
| Backend total (after merging F01) | 1387/1655 = 83.8% | 234/296 = 79.1% |

The backend total fell from 89.2% / 87.6% because the merged F01 identity
code is counted now; the `tasks` figures are the comparable ones.

`tasks/repository.py` is SQL and is exercised by the integration suite only,
as in F02/F03 (justified scope exception). Integration and BDD runs are not
counted in these figures.

## BDD

- `cu18_asignar_tareas.feature`: 6 scenarios (CP-18-01..04, Dirección
  assigning, incompatible sensitivity).
- `cu19_revisar_cerrar_tareas.feature`: 6 scenarios, the first one being the
  official Annex C scenario `@CU19 @CP19_01` word for word (SRS p. 87), then
  approval, CP-19-02..05.

All 12 pass against the real API and PostgreSQL. None pending.
