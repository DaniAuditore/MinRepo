# F05 TDD evidence: CU-08 edit an assigned version

Branch `team/f04-f06-work` (same branch as F04/F06; CU-08 depends on the F04
active-task contract). Isolated PostgreSQL 17.12 (`psmr_test`, Compose project
`psmr-f04`). Python 3.12 from `uv.lock`; frontend checks on local Node
26.7.0 (pinned 24.14.1 not used). Credentials are local and synthetic; not
recorded. Backend commands run from `backend/` with `TEST_DATABASE_URL`
exported. Baseline before F05: 171 unit, 81 integration, 37 BDD, 38 frontend
passed.

SRS sources: RF-08 (p. 13), CU-08 (p. 36), CP-08-01..06 (pp. 62-63),
dictionary 3.2.26-3.2.28 (pp. 21-22), RN-07 and RN-10 (p. 20), CT-01, CT-04
and CT-07 (pp. 81-82), Annex C `@CU08 @CT01` (p. 87), D.8 (pp. 93-94),
fixtures F-V, F-T, F-E (p. 53).

## Cycle 1: backend (RF-08.1-08.6, CP-08-01..06, A1-A5, F1-F3)

- RED `762a08c`: `app/versions` signatures raising `NotImplementedError`,
  migration `0007_version_editing`, in-memory store, unit, integration and
  BDD tests (`cu08_editar_version.feature`, 7 scenarios, the first the
  official Annex C scenario word for word).

```text
uv run --locked pytest tests/unit -q          -> 36 failed (NotImplementedError), 171 passed
uv run --locked pytest tests/integration -q   -> 18 failed (404, routes absent), 82 passed
                                                 (the new DB-constraint test already passes)
uv run --locked pytest tests/bdd -q           -> 7 failed (404), 37 passed
uv run --locked alembic heads                 -> 0007_version_editing (head)
```

- GREEN `b4d03cd`: domain rules, service, PostgreSQL store, HTTP routes.
  Two new integration assertions read the error body without the project's
  `detail` envelope; corrected in the GREEN commit (test defect, not a
  behaviour change).

```text
new tests                                     -> 62 passed
uv run --locked pytest tests/unit -q          -> 207 passed
uv run --locked pytest tests/integration -q -rs -> 100 passed, 0 skipped
uv run --locked pytest tests/bdd -q           -> 44 passed
concurrency tests (-k "concurrent or simultaneous"), 5 runs -> 2 passed each
ruff check / format --check                   -> clean
```

Migration check on the disposable test database: `downgrade 0006_tasks`
removes `tag` and `version_revision_tag` (0 tables), `upgrade head` restores
them (2), then `downgrade base` and the database left empty. The test fixture
also upgrades from empty to head and downgrades to base for every
integration module.

- `4262bfa`: CP-08-01/02/04/06 through the real login boundary (cookie,
  Origin, `X-PSMR-Request`, missing-header denial). Not a TDD cycle.
  Integration 101 passed.

- After the handoff update: `test_cp_02_04_suspended_task_denies_saving`
  verifies with PostgreSQL that `suspend_open_tasks` leaves no save (403,
  no revision). Verification of existing behaviour, not a cycle.
  Integration 102 passed.

## Cycle 2: UI (version editor and tag catalog)

- RED `1a446db`: `frontend/tests/VersionEditor.test.tsx` (CP-08-01..06,
  F1, RN-07 controls, RF-08.2 earlier revision, opening from the task,
  Etiquetas section), typed client `src/api/versions.ts`, empty components.

```text
npx vitest run tests/VersionEditor.test.tsx -> 10 failed (headings, controls
                                               and sections not rendered)
npx vitest run                              -> 10 failed, 38 passed
```

- GREEN `b22ec63`: `VersionEditor.tsx`, `TagsView.tsx`, "Abrir ficha" in the
  task detail, `Etiquetas` in the navigation. The CP-08-03 assertion was
  changed to the effective `:disabled` state: a disabled fieldset does not
  set the control's own `disabled` property (the behaviour was already the
  intended one).

```text
npx vitest run     -> 48 passed
npm run lint       -> clean
npm run typecheck  -> clean
npm run build      -> built
```

## Unit coverage (unit tests only)

```text
uv run --project backend --locked pytest backend/tests/unit --cov=backend/app \
  --cov-config=backend/pyproject.toml --cov-branch     (from the repository root)
207 passed
```

| Scope | Lines | Branches |
|---|---|---|
| `versions` (module) | 304/351 = 86.6% | 60/66 = 90.9% |
| `versions/domain.py` | 100% | 100% |
| `versions/service.py` | 100% | 100% |
| `versions/api.py` | 79% | n/a |
| `versions/repository.py` | 41% (SQL, integration only) | n/a |
| Backend total | 1693/2008 = 84.3% | 294/362 = 81.2% |

Frontend (`npm run coverage`): `VersionEditor.tsx` 95.5% lines / 81%
branches; `TagsView.tsx` 95.65% / 100%; frontend total 94.74% / 83.37%.

## Browser check against the real API (not automated evidence)

Local Uvicorn and Vite, development database migrated to
`0007_version_editing`, synthetic accounts.

1. F1, Etiquetas: catalog without a creation form; a direct
   `POST /api/tags` from the page → 403 "Solo Dirección mantiene el catálogo".
2. D1 creates "Agua" → listed; "AGUA" → "La etiqueta ya existe".
3. D1 assigns a task on V25 to F1; D1 opens the ficha from it → read-only
   ("Solo lectura…"), no save button (Dirección also needs a task).
4. F1 opens the ficha from its task: vote disabled until Votación; saves
   resumen, estado activa, Votación, A favor and Agua → "Editable · revisión
   2 · F1".
5. A save based on r1 from the page → 409 "La ficha cambió…"; r2 unchanged.
6. "Ver r1" shows revision 1 by D1, empty. Adoption changed to Consenso →
   r3 with `voto` null; r2 still holds "A favor" (CT-07).
7. `audit_event`: `tag.created` {Agua}; `version.revision_saved` r2
   {fields resumen, estado, adopcion, voto; tags Agua}; r3 {adopcion, voto}.

Console: only the deliberately provoked 403 and two 409.
