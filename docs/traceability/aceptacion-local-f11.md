# Aceptación local F11

**Fecha:** 11/12/2026. **Revisión funcional:** `36a965bd440147876713c952db21df925fe08481`. Windows 11, Python 3.12.13, Node 24.14.1, PostgreSQL 17.12 aislado. Se cotejaron los dos SHA-256 del [inventario](../requirements/source-inventory.md) y se leyó el Anexo B del SRS 1.2 original (99 páginas físicas). Los originales permanecen locales.

`I` indica una prueba de integración con PostgreSQL; `B`, un escenario Gherkin ejecutado; `U`, una prueba unitaria; `V`, un recorrido de Edge. `I` usa autenticación real en identidad, tareas, edición y trazabilidad. Algunos escenarios de registros sustituyen la resolución inicial de identidad; en ellos el rol y el estado de la cuenta se leen de PostgreSQL. La aceptación no se basa en la columna histórica de [F10](aceptacion-f10.md).

Las pruebas `I` son de `backend/tests/integration`; las remitidas por archivo `.feature` ejecutan glue bajo `backend/tests/bdd`. Los resultados de ejecución están en [evidencias F11](../../evidence/final-validation/final-summary.md).

| CP | RF/CU | Página SRS | Resultado esperado | Prueba/comando | Resultado observado local | Evidencia | Estado |
|---|---|---:|---|---|---|---|---|
| CP-01-01 | RF-01.1/3 · CU-01 | 54 | F1 consulta con sesión; cerrada, pierde acceso. | B `identity.feature @CP01_01`; I `test_session_lifecycle_and_generic_denials` | Consulta identificada, logout y cookie revocada. | B, I | APROBADO LOCALMENTE |
| CP-01-02 | RF-01.2 · CU-01 | 54 | Cuenta inactiva con clave válida no inicia sesión. | I `test_account_creation_denial_and_deactivation_preserve_audit` | 401 genérico, sin cookie; cuenta sigue inactiva y sus sesiones revocadas. | I | APROBADO LOCALMENTE |
| CP-01-03 | RF-01.2 · CU-01 | 54 | Clave errónea denegada sin iniciar sesión ni filtrar datos. | I `test_session_lifecycle_and_generic_denials` | 401, sin cookie ni filas de sesión. | I, V | APROBADO LOCALMENTE |
| CP-02-01 | RF-02.1/2 · CU-02 | 55 | Alta A2 activa ACADE, con autor D1 y fecha. | I `test_direction_creates_an_active_academic_account_with_timestamped_audit` | Consulta de A2 y fila de auditoría con actor y fecha con zona. | I, V | APROBADO LOCALMENTE |
| CP-02-02 | RF-02.4 · CU-02 | 55 | D1 no puede dejar el sistema sin Dirección activa. | B `identity.feature @CP02_02`; I `test_two_self_deactivations_leave_one_active_director` | Una Dirección sigue activa; concurrencia produce 200/409 y un éxito auditado. | B, I, V | APROBADO LOCALMENTE |
| CP-02-03 | RF-02.1 · CU-02 | 55 | Funcionario no crea A2 ni aunque omita la UI. | I `test_account_creation_denial_and_deactivation_preserve_audit` | 403 directo, ningún alta A2; sólo los dos eventos esperados para F1. | I | APROBADO LOCALMENTE |
| CP-02-04 | RF-02.3 · CU-02 | 55 | Desactivar suspende la tarea, revoca y preserva autoría. | I `test_task_required_even_for_direction_and_deactivation_denies_save`; `test_pregrado_visibility_is_scoped_and_deactivation_suspends_open_work` | Tarea Suspendida, guardado 401, dos revisiones y autor A1 conservados. | I | APROBADO LOCALMENTE |
| CP-04-01 | RF-04.1/2 · CU-04 | 57 | Registrar solicitud F1 sin período ni resolución. | I `test_cp_04_01_submit_request_without_creating_resolution`; B `@CP04_01` | Autor F1, pendiente rev. 1, sin año/sesión ni filas de resolución o versión. | I, B | APROBADO LOCALMENTE |
| CP-04-02 | RF-04.1 · CU-04 | 57 | Exigir referencia y conservar formulario sin nuevo registro. | I `test_cp_04_02_missing_reference_is_reported_and_nothing_stored`; U `RequestsView` CP-04-02 | Campo de referencia, sin solicitud; cliente conserva datos. | I, U | APROBADO LOCALMENTE |
| CP-04-03 | RF-04.1 · CU-04 | 58 | A1 no puede solicitar clasificación. | I `test_cp_04_03_intern_cannot_request`; B `@CP04_03` | 403 y ningún registro nuevo. | I, B | APROBADO LOCALMENTE |
| CP-04-04 | RF-04.3/4 · CU-04 | 58 | Q1 vuelve a Pendiente tras corrección trazada; no se edita de nuevo. | I `test_cp_04_04_correct_returned_request_and_deny_pending_edit`; B `@CP04_04` | Conserva ambas referencias y observación, rev. 2, sin resolución. | I, B | APROBADO LOCALMENTE |
| CP-05-01 | RF-05.1/3/4 · CU-05 | 58–59 | Aprobación, resolución y primera versión Editable atómicas. | I `test_cp_05_01_approve_creates_resolution_version_and_link_atomically`, `test_failure_before_commit_leaves_no_partial_registration` | Una resolución, primera revisión, enlace y autor D1; fallo previo al commit deja Q1 pendiente. | I, B | APROBADO LOCALMENTE |
| CP-05-02 | RF-05.2 · CU-05 | 59 | Devolución sin observación rechazada; Q1 intacta. | I `test_cp_05_02_return_without_observation_changes_nothing`; U `RequestsView` CP-05-02 | Campo obligatorio, misma revisión y referencia; no hay decisión de devolución. | I, U | APROBADO LOCALMENTE |
| CP-05-03 | RF-05.1 · CU-05 | 59 | F1 no decide ni crea resolución. | I `test_cp_05_03_funcionario_cannot_approve`; B `@CP05_03` | 403, Q1 Pendiente y sin resolución. | I, B | APROBADO LOCALMENTE |
| CP-05-04 | RF-05.1/2 · CU-05 | 59 | Devuelta al autor con motivo y datos, sin alta. | I `test_cp_05_04_and_05_return_and_reject_keep_reason_without_resolution`; B `@CP05_04` | Devuelta con motivo conservado y sin resolución. | I, B | APROBADO LOCALMENTE |
| CP-05-05 | RF-05.1/2 · CU-05 | 59 | Rechazada con motivo, sin alta. | I `test_cp_05_04_and_05_return_and_reject_keep_reason_without_resolution`; B `@CP05_05` | Decisión Rechazada y motivo conservados, sin resolución. | I, B | APROBADO LOCALMENTE |
| CP-05-06 | RF-05.3 · CU-05 | 60 | Aprobar sin sesión CDH no altera Q1 ni crea resolución. | I `test_cp_05_06_approval_without_session_is_rejected`; B `@CP05_06` | Error de `session_id`, Q1 pendiente, ninguna resolución. | I, B | APROBADO LOCALMENTE |
| CP-06-01 | RF-06.1/3 · CU-06 | 60 | D1 crea resolución media, 2025/S25 Editable, sin Q1. | I `test_cp_06_01_create_directly_without_request` | Alta directa y primera revisión con dos eventos, sin solicitud ni certificación. | I, V | APROBADO LOCALMENTE |
| CP-06-02 | RF-06.2 · CU-06 | 60 | Sin sensibilidad no hay alta, versión ni éxito auditado. | I `test_cp_06_02_unclassified_creation_stores_nothing` | Campo marcado; tres conteos en cero. | I | APROBADO LOCALMENTE |
| CP-06-03 | RF-06.1 · CU-06 | 60 | F1 no crea directamente. | I `test_cp_06_03_funcionario_cannot_create_directly`; B `@CP06_03` | Denegación y ninguna resolución. | I, B | APROBADO LOCALMENTE |
| CP-07-01 | RF-07.1/3 · CU-07 | 61 | Agregar 2024/S24 Editable, sin modificar V25. | I `test_cp_07_01_add_period_preserving_history`; B `@CP07_01` | Dos períodos y sus primeras revisiones; V25 intacta, alta auditada. | I, B | APROBADO LOCALMENTE |
| CP-07-02 | RF-07.2 · CU-07 | 61 | Sólo una versión por clave de período. | I `test_cp_07_02_duplicate_period_keeps_a_single_version`, `test_database_enforces_unique_period_and_coherent_year` | 409 y un período por clave bajo restricción SQL. | I, B | APROBADO LOCALMENTE |
| CP-07-03 | RF-07.1 · CU-07 | 61 | A1 puede consultar RB y no agregar período. | I `test_cp_07_03_intern_with_read_access_cannot_add`; B `@CP07_03` | RB visible, mutación 403 y conteo inalterado. | I, B | APROBADO LOCALMENTE |
| CP-07-04 | RF-07.2 · CU-07 | 61 | Sesión inexistente señalada, sin cambiar historial. | I `test_cp_07_04_nonexistent_session_is_reported`; B `@CP07_04` | Error de campo; filas de versiones idénticas. | I, B | APROBADO LOCALMENTE |
| CP-08-01 | RF-08.1/2 · CU-08 | 62 | F1 guarda nueva revisión atribuida y conserva r1, Editable. | B `version_work.feature @CT01`; I `test_tag_permissions_and_previous_snapshot` | Nueva revisión con cambio y anterior consultable; UI de edición ejercitada en Edge. | I, B, V | APROBADO LOCALMENTE |
| CP-08-02 | RF-08.3 · CU-08 | 62 | F2 con r1 no sobrescribe r2 de F1. | B `@CT01`; I `test_parallel_saves_allow_only_one_revision` | Conflicto y dos revisiones; bajo concurrencia sólo se conserva el guardado aceptado. | I, B | APROBADO LOCALMENTE |
| CP-08-03 | RF-08.1 · CU-08 | 62 | F1 con lectura sin tarea no puede modificar revisión. | I `test_task_required_even_for_direction_and_deactivation_denies_save`, `test_suspended_assignment_blocks_edit_even_with_session` | Lectura 200; guardado 403 sin tarea/suspendida y sin revisión extra. | I | APROBADO LOCALMENTE |
| CP-08-04 | RF-08.4 · CU-08 | 62–63 | Etiqueta disponible y certificados existentes intactos. | I `test_tag_permissions_and_previous_snapshot`; U `test_catalog_requires_direction_and_records_only_success` | Alta y catálogo probados. No hubo certificado real para verificar su preservación. | I, U, V | PARCIAL |
| CP-08-05 | RF-08.5/6 · CU-08 | 63 | Aplicar etiqueta en revisión; preservar certificado previo si existe. | I `test_tag_permissions_and_previous_snapshot`, `test_postgresql_rejects_rewriting_saved_revisions` | Etiqueta persistida en borrador y snapshot previo inalterado; no se verificó la variante con certificado. | I, V | PARCIAL |
| CP-08-06 | RF-08.4 · CU-08 | 63 | F1 no amplía el catálogo; puede usar una etiqueta existente. | I `test_tag_permissions_and_previous_snapshot` | Alta 403, sólo una etiqueta en tabla; aplicación autorizada persistida. | I | APROBADO LOCALMENTE |
| CP-18-01 | RF-18.1–4 · CU-18 | 73 | Exigir título; tarea con un responsable, vencimiento opcional y avance trazado. | B `tasks.feature @CP18_01`; I `test_assignment_progress_and_scope`, `test_concurrent_progress_retry_persists_one_event` | Sin título no hay tarea; con mínimos En curso, historial de asignación/avance, un evento tras reintento. | I, B, V | APROBADO LOCALMENTE |
| CP-18-02 | RF-18.1 · CU-18 | 73–74 | F1 no delega a F2. | I `test_assignment_progress_and_scope` | 403 y conteo de tareas cero antes del alta legítima. | I | APROBADO LOCALMENTE |
| CP-18-03 | RF-18.4 · CU-18 | 74 | A1 no se autoasigna ni obtiene edición. | I `test_assignment_progress_and_scope`, `test_task_required_even_for_direction_and_deactivation_denies_save` | Autoasignación denegada y ninguna fila; acceso de edición depende de tarea activa. | I | APROBADO LOCALMENTE |
| CP-18-04 | RF-18.1 · CU-18 | 74 | Autoasignación de Funcionario trazada. | I `test_staff_and_direction_can_close_their_own_task` | Historial identifica F1 en `task.assign` de su propia tarea. | I | APROBADO LOCALMENTE |
| CP-19-01 | RF-19.1/2/4 · CU-19 | 74 | Término de A1, pendiente, cierre de F1 sin certificar. | I `test_practitioner_reports_supervisor_returns_and_closes`; B `@CP19_01` | Secuencia con autores A1 y F1; versión sigue Editable. | I, B, V | APROBADO LOCALMENTE |
| CP-19-02 | RF-19.1 · CU-19 | 74–75 | A1 no cierra directamente; tarea sigue En curso. | I `test_practitioner_reports_supervisor_returns_and_closes` | 403, estado intacto, secuencia sin cierre falso. | I | APROBADO LOCALMENTE |
| CP-19-03 | RF-19.2 · CU-19 | 75 | Devolución en blanco exige motivo y no cambia estado. | I `test_practitioner_reports_supervisor_returns_and_closes` | 422 y estado Pendiente de revisión; ninguna devolución extra en historial. | I | APROBADO LOCALMENTE |
| CP-19-04 | RF-19.2/4 · CU-19 | 75 | Volver a En curso, guardar motivo/avances, sin certificar. | I `test_practitioner_reports_supervisor_returns_and_closes` | Motivo y avance anterior preservados; la versión sigue Editable. | I, V | APROBADO LOCALMENTE |
| CP-19-05 | RF-19.3/4 · CU-19 | 75 | F1 cierra trabajo propio, sin segundo revisor ni certificar. | I `test_staff_and_direction_can_close_their_own_task` | Completada, evento `task.close` de F1 y versión Editable en BD. | I | APROBADO LOCALMENTE |
| CP-23-01 | RF-23.1/3 · CU-23 | 79–80 | D1 filtra F1/V25/fecha y ve evento sin modificarlo. | I `test_global_filters_and_authorized_resolution_history`; U `TraceView` | Filtro inclusivo en el instante persistido, un evento con actor y cambios; fila intacta. | I, U | APROBADO LOCALMENTE |
| CP-23-02 | RF-23.1 · CU-23 | 80 | F1 sin auditoría global y con historial autorizado separado. | I `test_global_filters_and_authorized_resolution_history`; B `@CP23_02` | 403 global y evento autorizado en historial del objeto. | I, B | APROBADO LOCALMENTE |
| CP-23-03 | RF-23.2 · CU-23 | 80 | A1 no obtiene autores, eventos ni contenido de RA alta. | I `test_assignment_loss_blocks_history_and_high_resolution_is_hidden` | 404 con la misma respuesta que un objeto ausente; pérdida de acceso por cierre también probada. | I | APROBADO LOCALMENTE |
| CP-23-04 | RF-23.2/3 · CU-23 | 80 | F1 ve eventos de RB y su versión sin adquirir auditoría global. | I `test_global_filters_and_authorized_resolution_history`; B `@CP23_04` | Historial autorizado incluye la edición de V25; global denegado. | I, B | APROBADO LOCALMENTE |
| CP-16-01 | RF-16.1/2/4 · CU-16 | 71 | Extraordinaria con tema y fechas Por confirmar. | I `test_cp_16_01_register_future_session_and_show_it_unconfirmed`; U `SessionsView` | Calendario con tipo/número/año/tema y sin fechas inventadas. | I, U | APROBADO LOCALMENTE |
| CP-16-02 | RF-16.2 · CU-16 | 71 | Rango inverso rechazado, datos conservados. | I `test_cp_16_02_inverted_range_is_rejected_without_a_session`; U `SessionsView` | Campo final marcado; formulario conserva datos, sin sesión ni auditoría. | I, U | APROBADO LOCALMENTE |
| CP-16-03 | RF-16.1 · CU-16 | 71 | A1 no gestiona sesiones. | I `test_cp_16_03_intern_cannot_register`; B `@CP16_03` | 403 y calendario sin fila nueva. | I, B | APROBADO LOCALMENTE |
| CP-16-04 | RF-16.1 · CU-16 | 72 | Extraordinaria sin tema no se registra. | I `test_cp_16_04_extraordinary_without_topic_is_rejected`; B `@CP16_04` | `topic` requerido; cero sesiones nuevas. | I, B | APROBADO LOCALMENTE |
| CP-16-05 | RF-16.4 · CU-16 | 72 | Conteos distintos de certificados autorizados. | Inspección estática y SRS. | Operación diferida. | [Alcance](../planning/avance-02.md) | NO APLICABLE AL ALCANCE |

**Balance:** 41 aprobados y 2 parciales de los 43 CP del alcance; 0 fallidos y 0 bloqueados. Los cuatro CP ejecutables de CU-16 se aprobaron aparte. La comprobación de denegaciones usa las aserciones citadas; no todas las pruebas capturan una instantánea independiente de cada campo y tabla de auditoría.

## Casos transversales

| CT | Página | Resultado observado en F11 | Estado |
|---|---:|---|---|
| CT-01 | 81 | Conflicto de revisión y preservación de la escritura ganadora (`@CT01`, `test_parallel_saves_allow_only_one_revision`, conexiones independientes). | APROBADO LOCALMENTE |
| CT-02 | 81 | Repetición incierta y aprobaciones concurrentes convergen en una resolución y versión (`@CT02`, `test_ct_02_concurrent_approvals_create_one_resolution`). | APROBADO LOCALMENTE |
| CT-03 | 82 | Historial y edición pierden acceso tras asignación/sensibilidad; autoría previa preservada en desactivación. Sensibilidad alta preparada en SQL; falta reclasificación operativa. | PARCIAL |
| CT-04 | 82 | Inmutabilidad de revisiones bajo SQL comprobada; no hay autorización de corrección certificada, recertificación ni estadísticas. | PARCIAL |
| CT-05 | 82 | No hay recertificación del mismo período para comprobar sustitución/conteo. | NO APLICABLE AL ALCANCE |
| CT-06 | 82 | Retirar un envío a certificación es diferido. | NO APLICABLE AL ALCANCE |
| CT-07 | 82 | Guardar Votación → Consenso retira sólo el voto vigente; la revisión anterior conserva el voto (`test_ct07_consensus_clears_only_the_current_vote`). | APROBADO LOCALMENTE |
| CT-08 | 82 | Se verificó suspensión y preservación de autoría anterior. Faltan comentarios y participación posterior de D/F. | PARCIAL |
| CT-09 | 82 | Favoritos y vínculos de fusión diferidos. | NO APLICABLE AL ALCANCE |
| CT-10 | 82 | Validaciones del borrador disponibles; falta aceptación de Dirección en certificación. | PARCIAL |
| CT-11 | 82 | Envío y certificación propia de Dirección diferidos. | NO APLICABLE AL ALCANCE |
| CT-12 | 82 | Motivo de voto No aplica validado en backend y UI; falta certificación y comprobación de conteos. | PARCIAL |
| CT-13 | 82 | Dirección crea etiqueta, F1 la aplica y guarda. Faltan envío, certificado y filtros autorizados de certificados. | PARCIAL |
| CT-14 | 82 | Conteo distinto de posturas en certificados diferido. | NO APLICABLE AL ALCANCE |

**Balance CT:** 3 aprobados, 6 parciales y 5 diferidos. Inspeccionar el código o leer un resultado heredado no acredita ejecución.
