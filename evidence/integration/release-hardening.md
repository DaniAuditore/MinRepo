# F10 — revisión de integridad, autorización y recuperación

La cobertura funcional por caso está en la [matriz granular](../../docs/traceability/aceptacion-f10.md). Las comprobaciones de PostgreSQL usan `psmr_test` en loopback y datos sintéticos. Las pruebas que sustituyen la resolución de identidad en escenarios de registros se complementan con `test_authenticated_intake_and_periods` y la regresión autenticada de tareas, revisiones e historial.

En el candidato `ddc7977`, `uv run --locked pytest tests/integration -q -rs` dio 70 aprobadas (18,56 s) y `uv run --locked pytest tests/bdd -q -rs` dio 29 aprobadas (6,03 s), sin omisiones. Edge comprobó la aplicación de extremo a extremo en otra base sintética mediante un recorrido dirigido. Los cambios visibles incluyeron la primera revisión guardada por el practicante, el cierre por Funcionario y la consulta de su evento en el historial autorizado.

## Reintentos en el alcance entregado

| Operación | Identidad y resultado ante una respuesta incierta | Evidencia |
|---|---|---|
| Solicitar clasificación | UUID de operación. Mismo autor y datos recuperan el resultado. Una corrección posterior se consulta en el historial de la solicitud. | `test_lost_response_retry_with_same_key_is_not_duplicated`, `RequestsView.test.tsx` |
| Aprobar clasificación | Solicitud y revisión, con sensibilidad y período comparados con la decisión. Repetición equivalente recupera el alta. Una decisión distinta devuelve 409. | `test_ct_02_repeated_approval_returns_the_same_registration`, `test_ct_02_concurrent_approvals_create_one_resolution` |
| Alta directa | UUID de operación, autor, datos y período inicial. El alta original sigue reconocible después de agregar otros períodos. | `test_retry_with_same_key_does_not_duplicate` en `test_records_direct.py` |
| Agregar período | Una clave de resolución, año y sesión en PostgreSQL. Tras 409 se consulta el listado autorizado de versiones. | `test_cp_07_02_duplicate_period_keeps_a_single_version`, `test_database_enforces_unique_period_and_coherent_year` |
| Asignar tarea | UUID de operación, asignador y datos. Se serializa bajo el bloqueo de ciclo de cuentas. | `test_assignment_progress_and_scope`, `test_assignment_validates_draft_and_replays_only_the_original_operation` |
| Registrar avance | UUID con ámbito de tarea y responsable. Un evento guarda efecto y clave. La limitación de F10 al recargar se corrigió en [F11](../../docs/adr/008-progress-retry.md). | `test_concurrent_progress_retry_persists_one_event`, `TasksView.test.tsx`, [TDD F10](../tdd/release-hardening.md) |
| Guardar versión | Revisión esperada. Un conflicto obliga a recargar; una escritura sin cambios devuelve la última revisión sin nuevo evento. | `test_parallel_saves_allow_only_one_revision`, `test_save_revision_with_current_tags_keeps_author_and_previous_content` |
| Reportar término, devolver o cerrar | Transición por estado bajo bloqueo de tarea. Tras una respuesta incierta se consulta el estado y la secuencia de eventos. | `test_practitioner_reports_supervisor_returns_and_closes`, `test_staff_and_direction_can_close_their_own_task` |
| Desactivar cuenta | Se retorna el estado inactivo ante una repetición autorizada. La última Dirección y las sesiones se comprueban dentro de sus transacciones. | `test_two_self_deactivations_leave_one_active_director`, `test_deactivation_protects_last_director_and_replays_without_another_event` |

## Fronteras y evidencia

| Comprobación | Evidencia y observación |
|---|---|
| Credenciales y sesión | `test_identity_credentials.py` y `test_session_lifecycle_and_generic_denials` cubren Argon2id, digest persistido, atributos de la cookie, revocación y cierre. `test_bootstrap_has_local_provenance_and_only_runs_once` prueba provisión local y unicidad. |
| Origen y cabecera | `test_csrf_expiry_and_redacted_validation` prueba ausencias, `null`, origen distinto, vencimiento y validación redactada. `current_account_id` exige la frontera en las rutas de mutación que dependen del actor y el router de identidad la exige en sus mutaciones propias. |
| Roles y sensibilidad | `test_consultation_filters_by_role_and_sensitivity`, `test_pregrado_visibility_is_scoped_and_deactivation_suspends_open_work` y `test_assignment_loss_blocks_history_and_high_resolution_is_hidden` prueban visibilidad de los cuatro roles y pérdida de acceso vigente. |
| Bloqueos y rollback | `test_expiry_during_business_lock_rolls_back_the_version` comprueba expiración y rollback durante espera. `test_two_self_deactivations_leave_one_active_director`, `test_parallel_saves_allow_only_one_revision` y `test_ct_02_concurrent_approvals_create_one_resolution` comprueban los resultados simultáneos con conexiones independientes. `test_failed_session_commit_changes_neither_cookie_nor_server_state` y `test_failure_before_commit_leaves_no_partial_registration` comprueban rollback. |
| Inmutabilidad | `test_postgresql_rejects_rewriting_saved_revisions` rechaza UPDATE y DELETE. `test_tag_permissions_and_previous_snapshot` preserva una revisión anterior al guardar etiquetas en una nueva. El fixture es una revisión sintética, sin evidencia de ejecución de certificación. |
| Borrado definitivo | La inspección de routers de trazabilidad y versiones muestra rutas de consulta y agregado de revisiones. `test_global_filters_and_authorized_resolution_history` confirma 405 ante DELETE de historial. El ciclo de certificación y la comprobación completa de CT-04/05 están diferidos. |
| Migración | `test_task_progress_key_upgrade_preserves_legacy_audit` conserva un evento de 0008, agrega 0009 y verifica el índice único. `test_migration.py` comprueba la cadena inicial y la suite instala el head en cada base vacía de módulo. |

## Deuda y límites de la revisión

| Estado | Observación | Efecto y siguiente comprobación |
|---|---|---|
| Resuelta | Reintento de avance sin identidad y replays permisivos en altas y aprobaciones. | Regresiones RED/GREEN y verificación persistente. |
| Aceptada | Deprecación de TestClient con HTTPX y ESLint 9 fuera de soporte. | Se conservaron lockfiles y las suites siguen ejecutables. Evaluar migración de herramientas después de la entrega. |
| Aceptada | El volumen de scanner del Compose general incluye el checkout. | F10 analizó un clon separado con los dos informes unitarios y sin credenciales dentro. El procedimiento de la entrega conserva esa separación. |
| Diferida | Certificación, reclasificación, comentarios y estadísticas del alcance posterior. | Completar los CT parciales con operaciones reales de la fase que corresponda. |
| Pendiente de evidencia | Pérdida de respuesta después de un ciclo completo de devolver y volver a reportar, y matriz sistemática de orígenes para cada mutación. | La consulta del historial y el estado vigente están disponibles. Las pruebas citadas cubren las transiciones y la frontera común. |
