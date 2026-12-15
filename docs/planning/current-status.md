# Foro 07 — Evaluación con SonarQube

Rama `feature/sonarqube-quality-analysis`. Comparación de la revisión original `98c071c2ff4030bb8e150baecbad90acbc462377` con `ec7863311504f82af342fb79f34ce5d396e82f9a` en Standard Experience. SonarQube confirmó `FIXED` para H01 y H02. Code Smells 141 → 139, cobertura global 80,9 % → 81,1 %, duplicación 0,6 % en ambas e issues activos nuevos 0. Quality Gate `OK` en ambos análisis. [Comparación del foro](../sonarqube/comparacion_metricas.md)

Las verificaciones de `scripts/pruebas-sonar.py` aprobaron 322 pruebas en la revisión posterior (164 unitarias, 78 de integración, 34 BDD y 46 frontend) y los chequeos de Ruff, ESLint, TypeScript y build. `scripts/analizar-sonar.py` y `scripts/comparar-sonar.py` respaldan la comparabilidad y la resolución de los issues. H03, la complejidad del alcance del historial, queda pendiente junto con la deuda restante. [Informe y reproducción](../sonarqube/README.md)

El cierre documental incorporó capturas del estado corregido de H01 y H02 y generó los formatos PDF y Word desde `informe.md` con `python scripts/exportar-informe.py --docker`. Se verificaron la maquetación de ambos formatos y el manifiesto SHA-256. [Informe PDF](../sonarqube/Informe_SonarQube_MinRepo.pdf) · [Informe Word](../sonarqube/Informe_SonarQube_MinRepo.docx) · [Auditoría](../sonarqube/auditoria_final.md)

# F12 — CU-08 completo; candidato de Avance 02

Rama `team/final-validation`. Revisión funcional y SonarQube: `ac51229eb51b9003773e923dc769ea585b880e6a`. **43/43 CP de alcance y 10/24 CU completos (41,67 %)**. CP-08-04/05 aprobados localmente con una certificación sintética persistida y una copia de trabajo independiente. [Matriz](../traceability/avance-02.md) · [Cierre F12, comandos y resultados](../../evidence/f12/README.md).

**320 pruebas aprobadas:** 162 backend unitarias, 78 de integración PostgreSQL, 34 BDD y 46 frontend. Cobertura unitaria de líneas/ramas: backend 85,05 % / 80,91 %, frontend 91,65 % / 78,95 %. Ruff, ESLint, TypeScript, build, migración desde base vacía y desde `0009`, y recorrido Edge de catálogo/edición aprobados. Head único `0010_certified_history`. [SonarQube F12](../../evidence/sonarqube/f12-local/README.md): gate aprobado frente a F00, 84,5 % cobertura nueva, 0,29172 % duplicación nueva y cero hallazgos abiertos.

CU-16, CT-04 y CT-13 siguen parciales. Envío, certificación y reapertura como operaciones, recertificación y estadísticas quedan diferidos; no se inicia otra fase. **Siguiente:** confirmar la sección, revisar y exportar el informe de hasta 30 páginas, grabar el video de hasta cinco minutos y enlazar las evidencias y el [CI de la rama](https://github.com/DaniAuditore/MinRepo/actions?query=branch%3Ateam%2Ffinal-validation). La consolidación hacia `feature/avance-02` conserva los commits; la etiqueta queda pendiente de autorización.

## F11 — Candidato técnico verificado; aceptación normativa parcial (histórico)

`team/final-validation` parte de `4c14e199debc470a7294a3d124d47c9530f3559f`. Revisión funcional comprobada: `36a965bd440147876713c952db21df925fe08481`; [CI](https://github.com/DaniAuditore/MinRepo/actions/runs/48807491138) y [Sonar local](../../evidence/sonarqube/f11-local/README.md) aprobados. El checkout original y sus cambios `.atl/` se conservaron.

En Windows, sobre PostgreSQL aislado 17.12, aprobaron **162 unitarias backend, 72 de integración, 29 BDD y 46 frontend**; cero fallos u omisiones. Ruff, ESLint, TypeScript, build, Compose y migraciones aprobaron. Head real `0009_task_progress_key`; se verificó `0008` → `0009`. [Comandos, tiempos, cobertura y Edge](../../evidence/final-validation/final-summary.md).

F11 cotejó ambos originales y los 43 CP. **41 aprobados y 2 parciales (CP-08-04/05)**: no hubo certificado real con el que verificar preservación. Esta clasificación no acredita el 40 %: **9/24** CU completos, CU-08 y CU-16 parciales; 3 CT aprobados, 6 parciales y 5 diferidos. [Matriz](../traceability/aceptacion-local-f11.md).

Se corrigieron la pérdida de identidad del avance al recargar y la respuesta inconsistente al pedir un historial inaccesible. Se actualizaron ESLint y el transporte de TestClient; ninguna migración nueva. Cobertura backend 85,05 % / 80,91 %, frontend 91,65 % / 78,95 % y trazabilidad 86,54 % / 76,19 %. Sonar 84,5 % de cobertura nueva y 0,30468 % de duplicación nueva; A/A/A y cero hallazgos.

**Próxima acción:** que el equipo acuerde con el evaluador el tratamiento de CP-08-04/05 o aporte evidencia de un certificado real sin ampliar F11. Después, revisar la consolidación sin squash, confirmar la portada, exportar PDF ≤30 páginas y grabar video ≤5 min en la [demo local](../delivery/demo-local.md). Reservar cambio de rama predeterminada y etiqueta para aprobación del propietario.

## F10 — Candidato de Avance 02 integrado (histórico)

Rama `team/recovery-integration`, actualizada por avance rápido a partir de `team/release-hardening` (`5751b51`). La revisión funcional y analizada `ddc7977e908811eaf27bbd05095ce2d4040f67ff` conserva **10/24 CU completos (41,67 %)**. CU-16 queda parcial. La [matriz granular](../traceability/aceptacion-f10.md) documenta los 43 CP de alcance y los 14 CT del SRS. Al retomar el trabajo se compararon los SHA-256 del SRS y la pauta oficial en el checkout original con el [inventario](../requirements/source-inventory.md); ambos coinciden.

| Verificación | Comando y resultado |
|---|---|
| Backend unitario | `uv run --project backend --locked pytest backend/tests/unit --cov=backend/app --cov-config=backend/pyproject.toml --cov-branch`: **139** pruebas, **82,63 %** líneas, **75,00 %** ramas. |
| PostgreSQL aislado | Desde `backend`, `uv run --locked pytest tests/integration -q -rs` y `uv run --locked pytest tests/bdd -q -rs`: **70** integración, **29** BDD, sin omisiones. |
| Alembic y calidad estática | `uv run --locked alembic heads` muestra `0009_task_progress_key`. `alembic upgrade head --sql`, Ruff y formato aprobados. Migración desde base vacía y desde 0008 con auditoría histórica comprobadas. |
| Frontend | `npm --prefix frontend run coverage`: **40** pruebas, **91,72 %** líneas y **78,07 %** ramas. ESLint, TypeScript y build aprobados. |
| Compose y navegador | `docker compose --env-file .env.example --profile test --profile quality config -q` pasó. En Edge se comprobó el flujo de cuentas, sesiones, solicitud, aprobación, períodos, tareas, revisión, historial y cierre con otro PostgreSQL sintético. |
| SonarQube | Gate aprobado con **82,5 %** cobertura nueva, **0,30935 %** duplicación nueva y cero hallazgos abiertos. [Resultados y metodología](../../evidence/sonarqube/final/README.md). |

Se corrigieron el avance duplicado y la aceptación silenciosa de datos diferentes al repetir un alta o una aprobación. Las [regresiones RED/GREEN](../../evidence/tdd/release-hardening.md) preceden los cambios y se conservaron por separado. Las suites usaron Python 3.12.6, uv 0.10.9, Node 25.9.0 y npm 11.12.0 con los lockfiles existentes. CI usa las versiones fijadas en el workflow. Quedan las advertencias de TestClient y de ESLint 9 sin soporte, y la cobertura de ramas frontend por debajo de la meta interna del 80 %.

El PR histórico #1 ya está incorporado. Del #2 se conservaron las adaptaciones de inmutabilidad y la prueba de tarea suspendida. El [PR #3](https://github.com/DaniAuditore/MinRepo/pull/3) conserva los commits originales de F10; su [CI en `5751b51`](https://github.com/DaniAuditore/MinRepo/actions/runs/48710938706) aprobó `api` y `web`. El [informe](../delivery/avance-02-informe.md) y el [guion](../delivery/avance-02-video.md) identifican la rama de entrega. El SHA de la documentación se obtiene con `git rev-parse HEAD`.

La rama `feature/avance-02` y los tres PR se mantienen sin cambios. El avance rápido no requiere migrar datos existentes fuera del despliegue normal; `0009_task_progress_key` es aditiva y el cliente de F10 envía `Idempotency-Key` para registrar avances.

**Próxima acción de entrega:** confirmar la sección con la pauta o la nómina, grabar el video, y mantener el SHA comprobado en los enlaces que reciba el evaluador. Etiqueta propuesta `avance-02-v1.0` después de confirmar el commit de entrega. Certificación, CT diferidos y conteos de CU-16 quedan para su fase autorizada.

## Hito H — Avance 02 preparado para entrega

**10/24 CU completos (41,67 %)** en `team/recovery-integration`: CU-01/02/04/05/06/07/08/18/19/23. CU-16 sigue parcial. Revisión de código verificada y analizada: `2730c46f89c6ba2dafb4e90fe75f2fc9db93e5c6`. El último commit de continuidad puede consultarse con `git log -1 -- docs/planning/current-status.md`.

| Verificación | Resultado |
|---|---|
| Backend/PostgreSQL aislado | `uv run --locked pytest -q`: **222 aprobadas** (125 unitarias, 68 integración, 29 BDD); Ruff y formato aprobados. Head único `0008_immutable_revisions`; SQL offline comprobado. |
| Frontend | `npm run coverage`: **36 aprobadas**. ESLint, TypeScript y build aprobados. Navegador real: login, edición desde tarea, cierre, historial y logout. |
| Cobertura unitaria | Backend: **73,77 % líneas / 54,12 % ramas**. Frontend: **86,01 % líneas / 74,36 % ramas**. |
| SonarQube | **73,5 %** cobertura nueva y **0,34 %** duplicación nueva; cero hallazgos abiertos. Gate **no aprobado** por su umbral de cobertura nueva del 80 %. |

[Integración](../../evidence/integration/recovery.md) · [Unitarias](../../evidence/coverage/recovery.md) · [BDD](../../evidence/bdd/recovery.md) · [SonarQube](../../evidence/sonarqube/avance-02.md) · [CI de la rama](https://github.com/DaniAuditore/MinRepo/actions?query=branch%3Ateam%2Frecovery-integration)

- **Ramas del equipo:** [PR #1](https://github.com/DaniAuditore/MinRepo/pull/1) de Martín conservado por el merge `c15a3d0`. [PR #2](https://github.com/DaniAuditore/MinRepo/pull/2) de Esteban (`ef7e701`) implementa CU-18/08/19 en paralelo y conserva su historial en la rama original. No se fusionó completo: comparte el identificador `0006_tasks` con otro esquema y tiene un catálogo y rutas duplicados. Se adaptaron su trigger append-only (`021d9ff`) y la prueba de edición con tarea suspendida antes de cerrar análisis. Ambos PR seguían abiertos con CI verde al verificarlos.
- **Bloqueos y deuda:** el gate interno exige 80 % de cobertura nueva y quedan ramas backend por cubrir. CU-16, certificación, estadísticas y CT-04/05 completos siguen fuera del porcentaje. Para los archivos originales del SRS y la rúbrica, use solo la copia local.
- **Entregables preparados:** [informe Markdown](../delivery/avance-02-informe.md), [guion de 4:55](../delivery/avance-02-video.md) e [instrucciones](../../README.md). Checkpoint de calidad: `7c7c723`.
- **Próxima acción exacta:** completar integrantes y sección de la portada, exportar el informe a PDF (máximo 30 páginas) y grabar el video. No hay cambios locales de integración pendientes; las modificaciones previas de `.atl/` se preservaron en el checkout original.

## Hito F — Trazabilidad operativa

Rama `team/recovery-integration`; backend dirigido `2d5bec0`. **10/24 completos (41,67 %): CU-01/02/04/05/06/07/08/18/19/23.** CU-16 sigue parcial.

- Backend: 125 unitarias (73,82 % líneas / 54,62 % ramas), 64 de integración y 29 BDD, todas aprobadas. Frontend: 36 aprobadas (86,01 % líneas / 74,36 % ramas). Alembic: head único `0007_tags`. Ruff, ESLint, TypeScript y build aprobados.
- [Evidencia CU-23](../../evidence/tdd/recovery-integration.md): filtros globales de Dirección, paginación, historial de objeto con eventos de versiones y pérdida de acceso verificada. CT-04/05 completo requiere el ciclo de certificación fuera de alcance.
- Siguiente: consolidar el análisis SonarQube contra la línea base F00, corregir hallazgos bloqueantes/críticos y preparar el informe y el guion. Sin cambios locales de este hito pendientes.

## Hito E — Revisión y cierre de tareas

Rama `team/recovery-integration`; backend dirigido `ae82511`. **9/24 completos (37,50 %): CU-01/02/04/05/06/07/08/18/19.** CU-16 parcial.

- Pasaron 213 pruebas backend (123 unitarias, 74,98 % líneas / 58,28 % ramas) y 34 frontend (85,87 % líneas / 74,70 % ramas). Linters, formato Python, TypeScript y build aprobados.
- [Evidencia](../../evidence/tdd/recovery-integration.md): `@CU19 @CP19_01`, devolución con motivo, autocierre autorizado y constancia de que la versión sigue Editable. Para una asignación de Dirección a un practicante, se designa un Funcionario revisor; si asigna Funcionario, supervisa al practicante él mismo.
- Siguiente: implementar CU-23 sobre `audit_event`, verificar acceso vigente por objeto y preparar consolidación y entrega. Sin cambios funcionales de este hito pendientes.

## Hito D — Edición por tarea y cierre de CP-02-04

Rama `team/recovery-integration`; backend dirigido `ce57d7e`. **8/24 completos (33,33 %): CU-01/02/04/05/06/07/08/18.** CU-16 parcial. El flujo de desactivación preserva el historial, suspende la tarea, revoca la sesión y rechaza el guardado.

- Backend 209 aprobadas; 122 unitarias, 75,80 % líneas / 59,35 % ramas. Frontend 33 aprobadas, 85,93 % líneas / 73,01 % ramas. Lint, formato Python, TypeScript y build aprobados.
- [Evidencia](../../evidence/tdd/recovery-integration.md): escenario oficial `@CU08 @CT01`, conflicto concurrente real y preservación de instantánea sintética. CT-04 de certificación/estadísticas sigue pendiente.
- Siguiente: implementar los estados de revisión y cierre de CU-19 sobre `task`, sin tocar certificación. Después, CU-23 sobre `audit_event`. Sin cambios funcionales pendientes en el checkpoint.

## Hito C — Asignación y seguimiento de tareas

Rama `team/recovery-integration`; backend dirigido `612c097`. **6/24 completos (25 %): CU-01/04/05/06/07/18.** CU-02 y CU-16 siguen parciales.

- Backend: 201 aprobadas, con 118 unitarias (77,45 % líneas / 63,24 % ramas), integración y BDD sobre PostgreSQL aislado. Frontend: 32 aprobadas, 90,90 % líneas / 76,83 % ramas. Linters, formato Python, TypeScript y build aprobados.
- [Evidencia de tareas](../../evidence/tdd/recovery-integration.md). Una tarea tiene un único objetivo tipado; Pregrado solo ve resoluciones de sensibilidad baja ligadas a tareas abiertas y no obtiene acceso a otros períodos. Desactivar suspende tareas abiertas y revoca sesiones junto con su auditoría.
- Siguiente: implementar CU-08 sobre `version_revision`, verificar CP-02-04 de extremo a extremo y actualizar matriz. Después, revisión y cierre de tareas. Sin cambios funcionales pendientes en el checkpoint.

## Hito B — Identidad, clasificación y resoluciones integradas

Rama `team/recovery-integration`; revisión funcional `37f5a44`. **5/24 completos (20,83 %): CU-01/04/05/06/07.** CU-02 y CU-16 siguen parciales.

- Merge `c15a3d0` conserva el historial de Martín a partir de `518eaab`. Alembic tiene un único head `0005_integrate_identity_records`; las dos historias previas se pueden actualizar sin modificar migraciones publicadas.
- Regresión PostgreSQL: 189 aprobadas, incluidas 25 BDD. Backend unitario: 109 pruebas, 82,21 % líneas / 75,23 % ramas. Frontend: 30 pruebas, 93,52 % / 82,03 %. Ruff, ESLint, TypeScript y build aprobados. Navegador: login y vistas de sesiones, solicitudes y resoluciones con HTTP 200.
- Evidencias: [ciclo de integración](../../evidence/tdd/recovery-integration.md) y [handoff original](handoff-f02-f03.md). El backend comprueba la sesión en la transacción y antes del commit; la prueba de espera en PostgreSQL verifica rollback por expiración.
- Próximo paso: CU-18, asignación y seguimiento; enlazar Pregrado a objetos de sensibilidad baja y suspender tareas al desactivar. CP-02-04 requiere además el guardado de CU-08. Sonar sigue pendiente hasta la consolidación. Sin cambios locales funcionales pendientes en el checkpoint.

## Hito A — Identidad operativa

Rama `team/recovery-integration`. Revisión funcional verificada: `8fba3ab` (backend `45c4422`). Fuentes privadas comprobadas contra los hashes del [inventario](../requirements/source-inventory.md). **1/24 completo (CU-01); CU-02 parcial**: la revocación funciona; faltan suspensión de tareas y rechazo de edición en CP-02-04. CU-16 aún no integrado.

- PostgreSQL aislado: 34 pruebas backend aprobadas (incluye 2 BDD de identidad); Ruff lint y formato aprobados. Unitarias: 19, 60,78 % líneas / 15,62 % ramas.
- Frontend: 7 pruebas, 85,83 % líneas / 63,21 % ramas; ESLint, TypeScript y build aprobados. Navegador real: acceso de Dirección, lista de cuentas, restauración tras recarga y cierre; desarrollo usa otra base.
- Evidencia: [F01](../../evidence/tdd/f01-identity.md). Bootstrap registra procedencia local sin actor autenticado. El downgrade de esa revisión requiere una base donde no existan eventos de bootstrap.
- Pendientes del hito: regresiones adicionales de espera y rollback; cobertura unitaria backend por debajo del umbral oficial. Sonar consolidado pendiente.
- Próximo paso: incorporar `origin/team/f02-f03-records` (`518eaab`) conservando commits y conectar autenticación y CSRF a sus transacciones. Los cambios previos de `.atl/` permanecen en el checkout original; no hay cambios funcionales pendientes en este checkpoint.

## Historial de reconciliación documental de F01

Checked `feature/avance-02` at `efacc928d7e5b062fcc51fbff48fb2955c4165f8`. The two private local sources are available. The PDF has 99 physical pages, revision 1.2 dated 25/09/2026 and 24 CU. Source hashes and the actual rubric filename are in the [inventory](../requirements/source-inventory.md). The [traceability matrix](../traceability/avance-02.md) now cites eleven CU. This supersedes the source-absence statements in the historical F00 handoff below. No F01 business tests passed at this checkpoint; **0/24 complete**. Next: security design and observed RED/GREEN cycles on this branch. Do not start F02.

F01 storage checkpoint: [observed PostgreSQL RED/GREEN](../../evidence/integration/identity-storage.md). RED `5b7bb66` precedes `0002_identity`: account, digest-only session and audit tables, with tested downgrade. Backend regression: 16 passed, one existing deprecation warning. This is storage infrastructure, not working login, administrative authorization or successful audit. F01 BDD, UI, concurrency, coverage and Sonar remain pending.

Independent verification at `25cebf9` confirmed digest length, expiry boundary, duplicate rejection, foreign keys, unchanged data after failed writes, rollback and fresh downgrade. The native review of that revision was approved and acknowledged. Its regression probes now run in the repository: four migration tests and 18 backend tests passed on isolated PostgreSQL, with the existing test-client warning. Downgrade **drops** identity and audit data: a reversible schema is not a data recovery plan. Never run this verification against development or a populated deployment. Next: secure bootstrap, authentication and session lifecycle. Permission to push **subsequent** F01 commits to `origin/feature/avance-02` supersedes the previous local-only instruction, not the ban on publishing the original sources.

## Historical Phase 00 handoff

Branch `feature/avance-02`; base `54d67ca945672eb5e3e2c817bdef1437253b47e8`; first tracking commit `10c6c0d`. Use `git rev-parse HEAD` for the exact checkout (a commit cannot contain its own SHA). No push or merge.

Remote heads were independently checked using anonymous HTTPS: `dev` matched the base; `main` was `0a8df41`; `feature/prototipoV2` was `66b5d12`. No `feature/avance-02` was advertised. The pre-existing `.atl/skill-registry.md` modification, untracked `.atl/.skill-registry.cache.json` and ignored `.playwright-mcp/` are unrelated; do not stage or discard them.

Environment at audit: Git 2.53.0.windows.2; `py -3.12` 3.12.10 (plain `python` resolves to a Store alias); uv 0.10.9; Node 24.14.1; npm 11.11.0; Docker CLI 29.2.1, Compose 5.1.0. Docker Desktop Linux engine named pipe absent. PostgreSQL CLI/server and sonar-scanner not on PATH. About 37 GiB disk and 2 GiB physical memory free at observation. No tracked secret-shaped filenames or common private-key/GitHub/AWS markers in the targeted baseline scan; this is not a comprehensive secret audit.

See [sources](../requirements/source-inventory.md), [architecture](../architecture/overview.md), [decisions](../adr/), and [traceability](../traceability/avance-02.md). Official SRS and rubric are missing. Business implementation, business BDD, authentication, permissions, audit and certification: **none**. Next phase: F01 only after separate authorization and source reconciliation.

## Verified implementation

Checked infrastructure commit `aa590ce4825c1f2a4a98e2f112b8bab560b1fc29`. Obtain the handoff commit itself with `git log -1 --format=%H -- docs/planning/current-status.md`.

| Area | Evidence |
|---|---|
| Backend | RED `f702a22` (404), GREEN `688bd6d`; tested interpreter and CI pin: Python 3.12.13. `backend/uv.lock` accepts Python 3.12.x and locks FastAPI 0.166.0, Pydantic 2.14.4, SQLAlchemy 2.1.10, Alembic 1.20.1, psycopg 3.3.10, pytest 8.4.2 and pytest-bdd 8.1.0 |
| Database | Docker Desktop successfully started after initial failure. PostgreSQL 17.12, isolated actual migrations; `0001_baseline` creates no domain tables |
| Client | RED `cd96952`, GREEN `4c31950`; React 19.3.1, TS 5.9.3 strict, Vite 7.3.8, Vitest 4.1.12; retired root HTML/CSS/JS at `072467f`. React Router deliberately deferred until there is more than one application view |
| Verification | 11 Python unit, 3 integration (including the independent liveness regression), 1 Spanish infrastructure BDD, 5 component tests passed. Real browser showed both API status states. See [integration](../../evidence/integration/foundation.md), [BDD](../../evidence/bdd/infrastructure.md), [unit-only coverage](../../evidence/coverage/foundation.md) and [commands](../../README.md) |
| Quality | Ruff lint/format, ESLint, TS check and Vite build passed. Local installs from both lockfiles succeeded. Workflow defined, **not run on GitHub**. Python static type checker deferred; no claim of Python type-check success |

Debt: reconcile both official documents before F01; verify compatibility before changing the deprecated HTTPX test adapter or ESLint major; frontend branch coverage is below the internal target. Sonar measurements must come from a real completed analysis, not from the unit reports. No release, push or merge.

Final tested runtime revision: `afd9cea6de55c92eaa6d7be3ed6ddb1d0b83bbbb`. [Local Sonar evidence](../../evidence/sonarqube/baseline.md): gate PASSED, both coverage reports imported, 85.1% overall coverage. No new-code percentages on the initial baseline. Independent recheck closed the interpreter-pin and evidence chronology findings. The official source reconciliation is the remaining functional-documentation blocker.

The verification containers were stopped, not purged. On the original Windows account, resume the existing dashboard from the repo root with `docker compose --env-file "$env:LOCALAPPDATA\PSMR\phase00-10c6c0d\compose.env" -p psmr-f00-10c6c0d --profile quality up -d sonar`. That user-local directory holds the instance configuration and the account-bound encrypted `local-admin.clixml`; do not publish or log either. A fresh clone on any other machine should follow the README rather than use that path. The scanner token was revoked. The two temporary implementation worktrees were removed; historical branches remain unchanged.

## Final review and follow-ups

The infrastructure slice through `784d01b` was approved and acknowledged after four review lenses, with no blocking findings. This does not authorize publication. Ten advisory findings remain for subsequent work:

- **Local credentials:** keep real `.env` files outside the checkout when scanning (as in the measured run); the scanner currently mounts the whole checkout read-only. Replace all example passwords before first startup. Use three distinct passwords and repeat the corresponding value exactly in each URL.
- **Environment isolation:** use a unique Compose project name and free ports per checkout. The current PostgreSQL readiness probe checks a local socket; it does not establish that TCP authentication works. The recorded migration exercises the real TCP connection.
- **CI evidence:** retain LCOV when a later build fails, detect missing reports rather than treating upload warnings as success, and align the API step label with the actual commands.
- **Liveness evidence:** the regression proves HTTP responses do not require a *successful* database connection. It does not instrument attempts or test configuration at import time in a fresh Python process.
