# Integración autenticada de F02/F03

El merge `c15a3d0` preservó los ciclos de Martín y unió las dos historias de Alembic en `0005_integrate_identity_records`. Las pruebas nuevas cruzan RF-04–07 y el límite de sesión del ADR 007 mediante cookies reales y PostgreSQL.

- **RED:** desde `backend`, `uv run --locked pytest -q tests/integration/test_authenticated_records.py`, con `TEST_DATABASE_URL` aislada: 2 fallos esperados. Los routers respondieron 401 incluso con una sesión real: faltaba aplicar CSRF y conectar una autorización transaccional.
- **GREEN:** mismo comando, 2 aprobadas. El flujo autenticado cubre devolución/corrección, registro, reintento, sensibilidad, alta directa, nuevo período, denegaciones y cierre. Una conexión independiente bloquea la resolución; el guardado que supera la expiración durante la espera responde 401 y la revisión y auditoría se revierten.
- Regresión: `uv run --locked pytest -q`, 189 aprobadas. `uv run --locked ruff check .` y `uv run --locked ruff format --check .`, aprobados.
- Cobertura unitaria: backend 109 pruebas, 82,21 % líneas y 75,23 % ramas (`uv run --locked pytest tests/unit --cov=app --cov-branch --cov-report=xml -q`); frontend 30 pruebas, 93,52 % líneas y 82,03 % ramas (`npm run coverage`). ESLint y build con TypeScript aprobados.
- Navegador, base de desarrollo separada: login real como Dirección y pantallas de sesiones, solicitudes y resoluciones con respuestas 200; el cierre ocultó la navegación de negocio.

## CU-18 — Asignación y progreso

- **RED:** desde `backend`, `uv run --locked pytest -xq tests/integration/test_tasks.py tests/unit/test_task_rules.py tests/bdd/steps/test_cu18_tasks.py`, PostgreSQL aislado: 1 fallo esperado, `POST /api/tasks` devolvió 404 en vez de validar el título (CP-18-01). La ejecución se detuvo al primer fallo.
- **GREEN backend:** mismo comando, 12 pruebas aprobadas (9 unitarias, 2 de integración con sesión real, 1 BDD). Ruff lint aprobado.
- **RED frontend:** `npm run test -- --run tests/TasksView.test.tsx`: un fallo esperado, faltaba la navegación a Tareas.
- **GREEN frontend:** `npm run coverage`: 32 aprobadas, 90,90 % líneas / 76,83 % ramas; asignación y registro de avance verificados por componentes. ESLint, TypeScript y build aprobados.
- Regresión backend: 201 aprobadas; 118 unitarias, 77,45 % líneas / 63,24 % ramas. Ruff lint y formato aprobados. La desactivación suspende tareas abiertas con un evento en la misma transacción; CP-02-04 sigue parcial hasta verificar rechazo de guardado.

## CU-08 — Guardado de revisiones y verificación de CP-02-04

- **RED:** `uv run --locked pytest -xq tests/integration/test_version_work.py tests/unit/test_version_content.py tests/bdd/steps/test_cu08_work.py`, desde `backend` con PostgreSQL aislado: 1 fallo esperado, el guardado sin tarea devolvió 404 porque no existía la ruta; se esperaba una denegación 403.
- **GREEN backend:** mismo comando: 8 aprobadas, incluido el escenario oficial `@CU08 @CT01`. Dos conexiones con la misma revisión producen un guardado y un 409. La verificación de CP-02-04 conserva la revisión previa, suspende la tarea y niega el guardado desde la sesión revocada. Ruff lint aprobado.
- **RED frontend:** `npm run test -- --run tests/VersionEditor.test.tsx`: un fallo esperado; no existía la acción «Editar versión asignada».
- **GREEN frontend:** `npm run coverage`: 33 aprobadas, 85,93 % líneas / 73,01 % ramas. ESLint, TypeScript y build aprobados.
- Regresión backend: 209 aprobadas; 122 unitarias, 75,80 % líneas / 59,35 % ramas. Ruff lint y formato aprobados. El CP-08-05 usa una instantánea anterior sintética para comprobar que no se sobrescribe contenido; no se declara ejecutado CT-04 completo (requiere certificación y estadísticas).

## CU-19 — Reporte, devolución y cierre

- **RED:** `uv run --locked pytest -xq tests/integration/test_task_review.py tests/unit/test_task_review_rules.py tests/bdd/steps/test_cu19_review.py`, desde `backend` con PostgreSQL aislado: un fallo esperado en el primer caso, faltaba la ruta de revisión (404 en vez de denegar 403 al practicante).
- **GREEN backend:** mismo comando, 4 aprobadas. El escenario oficial `@CU19 @CP19_01` separa el reporte de la aprobación; las pruebas confirman autoría, observación obligatoria, devolución, autocierre autorizado y que el cierre no toca la versión ni sus revisiones.
- **RED frontend:** `npm run test -- --run tests/TasksView.test.tsx -t "explicit approval"`: un fallo esperado; faltaba la acción «Aprobar cierre».
- **GREEN frontend:** `npm run coverage`: 34 aprobadas; 85,87 % líneas / 74,70 % ramas. ESLint, TypeScript y build aprobados.
- Regresión backend: 213 aprobadas; 123 unitarias, 74,98 % líneas / 58,28 % ramas. Ruff lint y formato aprobados.

## CU-23 — Auditoría global e historial autorizado

- **RED:** `uv run --locked pytest -xq tests/integration/test_traceability.py tests/unit/test_audit_rules.py tests/bdd/steps/test_cu23_trace.py`, desde `backend` con PostgreSQL aislado: un fallo esperado; no existía la auditoría global (404 en vez de 403 para un funcionario).
- **GREEN backend:** mismo comando, 5 aprobadas. Verifica filtros y paginación, denegación global, eventos de versiones dentro de su resolución y pérdida de acceso al cerrar la tarea, desactivar la cuenta o aumentar la sensibilidad.
- **RED frontend:** `npm run test -- --run tests/TraceView.test.tsx`: un fallo esperado; faltaba navegación a «Trazabilidad».
- **GREEN frontend:** `npm run coverage`: 36 aprobadas; 86,01 % líneas / 74,36 % ramas. ESLint, TypeScript y build aprobados.
- Regresión backend: 125 unitarias (73,82 % líneas / 54,62 % ramas), 64 de integración y 29 BDD, todas aprobadas. Alembic tiene un único head `0007_tags`; Ruff lint y formato aprobados.

## Consolidación — Revisiones inmutables

- Adaptación de la guarda PostgreSQL de Esteban (`b4d03cd`) y de la prueba que aísla el efecto de suspender una tarea de la revocación de sesión (`ef7e701`), de `origin/team/f04-f06-work`.
- **RED:** `uv run --locked pytest -q tests/integration/test_version_work.py -k "rewriting or suspended"`: PostgreSQL todavía aceptaba modificar y borrar revisiones (2 fallos esperados); la guarda de edición por tarea suspendida ya pasó.
- **GREEN:** `uv run --locked pytest tests/integration/test_version_work.py -q`: 6 aprobadas. Ruff lint y formato aprobados; Alembic reportó un solo head `0008_immutable_revisions`.
