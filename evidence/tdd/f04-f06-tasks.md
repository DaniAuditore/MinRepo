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

## Unit coverage (unit tests only, README command from the repository root)

```text
uv run --project backend --locked pytest backend/tests/unit --cov=backend/app \
  --cov-config=backend/pyproject.toml --cov-branch --cov-report=term-missing
161 passed
```

| Scope | Lines | Branches |
|---|---|---|
| `tasks` (module) | 383/433 = 88.5% | 71/80 = 88.8% |
| `tasks/domain.py` | 100% | 100% |
| `tasks/service.py` | 99% | 35/36 |
| `tasks/api.py` | 96% | 100% |
| `tasks/repository.py` | 35% | n/a |
| Backend total | 1230/1379 = 89.2% | 226/258 = 87.6% |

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
