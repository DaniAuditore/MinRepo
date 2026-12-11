# Aceptación de Avance 02

Fuente funcional contrastada: SRS 1.2, 25/09/2026, 99 páginas físicas. Anexo B contiene **43 CP** para CU-01/02/04/05/06/07/08/18/19/23 y **5 CP** para CU-16. La [matriz general](avance-02.md) da las páginas por CU. Los estados reflejan las comprobaciones citadas y los límites de los datos sintéticos.

Los nombres de pruebas Python corresponden a `backend/tests/integration` y los archivos `.feature` a `backend/tests/bdd/features`. Los nombres `*.test.tsx` corresponden a `frontend/tests`. Las pruebas de React sustituyen el intercambio HTTP, mientras las suites de negocio comprueban la persistencia en PostgreSQL.

| RF | CU | CP/CT | Prueba exacta y evidencia | Resultado observado | Estado | Observaciones |
|---|---|---|---|---|---|---|
| RF-01.1/01.3 | CU-01 | CP-01-01 | `identity.feature @CP01_01`; `test_session_lifecycle_and_generic_denials` | F1 se autentica y su sesión deja de habilitar acceso tras el cierre. | Verificado | Cookie e invalidación del token comprobadas. |
| RF-01.2 | CU-01 | CP-01-02 | `test_account_creation_denial_and_deactivation_preserve_audit` | Sesión revocada y acceso denegado tras desactivar la cuenta, con el mismo mensaje genérico que una cuenta inexistente. | Verificado | F1 como cuenta sintética desactivada. |
| RF-01.2 | CU-01 | CP-01-03 | `test_session_lifecycle_and_generic_denials` | Credencial incorrecta devuelve 401 sin emitir cookie. | Verificado | El validador también evita reflejar contraseñas. |
| RF-02.1/02.2 | CU-02 | CP-02-01 | `test_account_creation_denial_and_deactivation_preserve_audit`; `task_context` en `test_tasks.py`; `Identity.test.tsx` | Alta, rol, estado, consulta y evento atribuido a Dirección. | Verificado | Fixture de tareas crea también ACADE y Pregrado. |
| RF-02.4 | CU-02 | CP-02-02 | `identity.feature @CP02_02`; `test_two_self_deactivations_leave_one_active_director` | Permanece una Dirección activa, incluso ante desactivaciones simultáneas. | Verificado | La prueba simultánea es adicional. |
| RF-02.1 | CU-02 | CP-02-03 | `test_account_creation_denial_and_deactivation_preserve_audit` | F1 recibe 403 y A2 no se inserta. | Verificado | La denegación se aplica en el servidor. |
| RF-02.3 | CU-02 | CP-02-04 | `test_task_required_even_for_direction_and_deactivation_denies_save` | Sesión inválida, tarea suspendida y guardado denegado. Persiste la revisión de A1. | Verificado | La evidencia de F04 sustituye el estado parcial de F01. |
| RF-04.1/04.2 | CU-04 | CP-04-01 | `test_cp_04_01_submit_request_without_creating_resolution`; `cu04_solicitar_clasificacion.feature @CP04_01` | Solicitud pendiente sin resolución ni versión y con período aún opcional. | Verificado | UI en `RequestsView.test.tsx`. |
| RF-04.1 | CU-04 | CP-04-02 | `test_cp_04_02_missing_reference_is_reported_and_nothing_stored`; `RequestsView.test.tsx`, prueba CP-04-02 | 422 indica referencia faltante, formulario conserva datos y PostgreSQL no registra solicitud. | Verificado | |
| RF-04.1 | CU-04 | CP-04-03 | `test_cp_04_03_intern_cannot_request`; `cu04_solicitar_clasificacion.feature @CP04_03` | A1 obtiene denegación sin inserción. | Verificado | |
| RF-04.3/04.4 | CU-04 | CP-04-04 | `test_cp_04_04_correct_returned_request_and_deny_pending_edit`; `cu04_solicitar_clasificacion.feature @CP04_04` | Misma solicitud corregida, trazada y pendiente. Segunda corrección denegada. | Verificado | UI en `RequestsView.test.tsx`. |
| RF-05.1/05.3/05.4 | CU-05 | CP-05-01 | `test_cp_05_01_approve_creates_resolution_version_and_link_atomically`; `test_failure_before_commit_leaves_no_partial_registration`; `RequestsView.test.tsx`, prueba CP-05-01 | Decisión atribuida a D1, una resolución y una versión Editable. Fallo de transacción deja el estado anterior. | Verificado | Reintento en CT-02. |
| RF-05.2 | CU-05 | CP-05-02 | `test_cp_05_02_return_without_observation_changes_nothing`; `RequestsView.test.tsx`, prueba CP-05-02 | Se exige motivo, sin decisión ni resolución. | Verificado | |
| RF-05.1 | CU-05 | CP-05-03 | `test_cp_05_03_funcionario_cannot_approve`; `cu05_resolver_clasificacion.feature @CP05_03` | Funcionario denegado, solicitud pendiente y ausencia de alta. | Verificado | |
| RF-05.1/05.2 | CU-05 | CP-05-04 | `test_cp_05_04_and_05_return_and_reject_keep_reason_without_resolution`; `cu05_resolver_clasificacion.feature @CP05_04` | Devuelta con motivo conservado y sin resolución. | Verificado | |
| RF-05.1/05.2 | CU-05 | CP-05-05 | `test_cp_05_04_and_05_return_and_reject_keep_reason_without_resolution`; `cu05_resolver_clasificacion.feature @CP05_05` | Rechazada con motivo conservado y sin resolución. | Verificado | |
| RF-04.2/05.3 | CU-05 | CP-05-06 | `test_cp_05_06_approval_without_session_is_rejected`; `cu05_resolver_clasificacion.feature @CP05_06` | Se exige sesión, sin aprobación ni alta. | Verificado | |
| RF-06.1/06.3 | CU-06 | CP-06-01 | `test_cp_06_01_create_directly_without_request`; `ResolutionsView.test.tsx`, prueba CP-06-01 | Una resolución media y una versión Editable 2025/S25, con origen directo y auditado. | Verificado | Sin certificación automática. |
| RF-06.2 | CU-06 | CP-06-02 | `test_cp_06_02_unclassified_creation_stores_nothing`; `ResolutionsView.test.tsx`, prueba CP-06-02 | Sensibilidad obligatoria, sin resolución, revisión ni auditoría de éxito. | Verificado | |
| RF-06.1 | CU-06 | CP-06-03 | `test_cp_06_03_funcionario_cannot_create_directly`; `cu06_crear_resolucion.feature @CP06_03` | Se deniega a Funcionario, ACADE y Pregrado sin alta. | Verificado | |
| RF-07.1/07.3 | CU-07 | CP-07-01 | `test_cp_07_01_add_period_preserving_history`; `ResolutionsView.test.tsx`, prueba CP-07-01 | Agrega 2024/S24 Editable con auditoría y conserva 2025/S25. | Verificado | Persistencia de períodos. Los certificados se evalúan en CT-04/05. |
| RF-07.2 | CU-07 | CP-07-02 | `test_cp_07_02_duplicate_period_keeps_a_single_version`; `test_database_enforces_unique_period_and_coherent_year` | Duplicado rechazado, clave de período única incluso en PostgreSQL. | Verificado | |
| RF-07.1 | CU-07 | CP-07-03 | `test_cp_07_03_intern_with_read_access_cannot_add`; `cu07_agregar_version.feature @CP07_03` | A1 puede leer la resolución y recibe 403 al agregar período, sin inserción. | Verificado | |
| RF-07.2 | CU-07 | CP-07-04 | `test_cp_07_04_nonexistent_session_is_reported`; `cu07_agregar_version.feature @CP07_04` | 422 en sesión y versiones previas intactas. | Verificado | |
| RF-08.1/08.2 | CU-08 | CP-08-01 | `version_work.feature @CT01`, pasos de F1; `test_tag_permissions_and_previous_snapshot` | F1 con tarea agrega una revisión. Las anteriores siguen accesibles. | Verificado | `VersionEditor.test.tsx` comprueba el guardado desde la interfaz. |
| RF-08.3 | CU-08 | CP-08-02 | `version_work.feature @CT01`; `test_parallel_saves_allow_only_one_revision` | Dos peticiones sobre r1 producen un 200 y un 409. Persiste la revisión aceptada. | Verificado | |
| RF-08.1 | CU-08 | CP-08-03 | `test_task_required_even_for_direction_and_deactivation_denies_save`; `test_suspended_assignment_blocks_edit_even_with_session` | Se deniega sin tarea activa y la tarea suspendida pierde facultad de editar. | Verificado | |
| RF-08.4 | CU-08 | CP-08-04 | `test_tag_permissions_and_previous_snapshot`; `test_catalog_requires_direction_and_records_only_success` | Dirección crea una etiqueta seleccionable, con auditoría y rechazo de duplicado. | Verificado | Conservación de revisiones y límite de certificación en CT-04/05. |
| RF-08.5/08.6 | CU-08 | CP-08-05 | `test_tag_permissions_and_previous_snapshot`; `test_postgresql_rejects_rewriting_saved_revisions` | Etiqueta válida en la revisión nueva. Snapshot sintético anterior intacto y protegido de UPDATE y DELETE. | Verificado | El fixture es una revisión histórica sintética. La certificación se difiere. |
| RF-08.4 | CU-08 | CP-08-06 | `test_tag_permissions_and_previous_snapshot` | F1 no puede crear una etiqueta y sí puede aplicar una existente. | Verificado | |
| RF-18.1/18.2/18.3/18.4 | CU-18 | CP-18-01 | `tasks.feature @CP18_01`; `test_assignment_progress_and_scope`; `test_concurrent_progress_retry_persists_one_event` | Título obligatorio, un responsable, tarea En curso sin vencimiento y avance trazable con reintento único. | Verificado | [TDD F10](../../evidence/tdd/release-hardening.md). |
| RF-18.1 | CU-18 | CP-18-02 | `test_assignment_progress_and_scope` | F1 no puede delegar en F2, sin tarea persistida. | Verificado | |
| RF-18.4 | CU-18 | CP-18-03 | `test_assignment_progress_and_scope`; `test_task_required_even_for_direction_and_deactivation_denies_save` | A1 no puede autoasignarse. Sin tarea activa se deniega el guardado. | Verificado | |
| RF-18.1 | CU-18 | CP-18-04 | `test_staff_and_direction_can_close_their_own_task`; `test_assignment_progress_and_scope` | Funcionario puede crear y consultar una tarea con asignador y responsable de la misma cuenta. | Verificado | Se conserva el evento de asignación. |
| RF-19.1/19.2/19.4 | CU-19 | CP-19-01 | `task_review.feature @CP19_01`; `test_practitioner_reports_supervisor_returns_and_closes` | Término de A1, estado pendiente y aprobación de F1. Autoría conservada y versión Editable. | Verificado | |
| RF-19.1 | CU-19 | CP-19-02 | `test_practitioner_reports_supervisor_returns_and_closes` | A1 no puede aprobar su tarea y el cierre requiere decisión válida. | Verificado | |
| RF-19.2 | CU-19 | CP-19-03 | `test_practitioner_reports_supervisor_returns_and_closes` | Observación en blanco rechazada y la tarea admite después la devolución observada. | Verificado | |
| RF-19.2/19.4 | CU-19 | CP-19-04 | `test_practitioner_reports_supervisor_returns_and_closes` | Regresa a En curso, con motivo de devolución y avances conservados. | Verificado | |
| RF-19.3/19.4 | CU-19 | CP-19-05 | `test_staff_and_direction_can_close_their_own_task` | Cierre propio de Funcionario o Dirección con auditoría. La versión sigue Editable. | Verificado | |
| RF-23.1/23.3 | CU-23 | CP-23-01 | `test_global_filters_and_authorized_resolution_history`; `TraceView.test.tsx`, prueba de filtros | D1 filtra por actor, versión y período. La fila expone actor, objeto y cambios y la UI presenta el detalle. | Verificado | |
| RF-23.1 | CU-23 | CP-23-02 | `traceability.feature @CP23_02`; `test_global_filters_and_authorized_resolution_history` | F1 recibe 403 en auditoría global y puede consultar historial autorizado. | Verificado | |
| RF-23.2 | CU-23 | CP-23-03 | `test_assignment_loss_blocks_history_and_high_resolution_is_hidden` | A1 queda sin acceso al historial de sensibilidad alta, y P1 pierde el de su antigua tarea al cerrarla. | Verificado | |
| RF-23.2/23.3 | CU-23 | CP-23-04 | `traceability.feature @CP23_04`; `test_global_filters_and_authorized_resolution_history` | F1 obtiene historial con eventos de su resolución y versión autorizadas. | Verificado | `TraceView.test.tsx` comprueba su presentación. |
| RF-16.1/16.2/16.4 | CU-16 | CP-16-01 | `test_cp_16_01_register_future_session_and_show_it_unconfirmed`; `SessionsView.test.tsx`, prueba CP-16-01 | La extraordinaria aparece en calendario con su tema y sin fechas inventadas. | Verificado | Es evidencia de la dependencia. |
| RF-16.2 | CU-16 | CP-16-02 | `test_cp_16_02_inverted_range_is_rejected_without_a_session`; `SessionsView.test.tsx`, prueba CP-16-02 | Rango inverso identificado, sin sesión persistida y con los datos aún en pantalla. | Verificado | |
| RF-16.1 | CU-16 | CP-16-03 | `test_cp_16_03_intern_cannot_register`; `cu16_sesiones.feature @CP16_03` | A1 recibe denegación y el calendario no adquiere una sesión nueva. | Verificado | |
| RF-16.1 | CU-16 | CP-16-04 | `test_cp_16_04_extraordinary_without_topic_is_rejected`; `cu16_sesiones.feature @CP16_04` | Se exige tema a las extraordinarias. | Verificado | |
| RF-16.4 | CU-16 | CP-16-05 | SRS p. 72 | Conteos certificados autorizados pendientes. | Pendiente | CU-16 no se contabiliza. |
| RF-16.3 | CU-16/CU-09 | CP-09-07 | SRS pp. 16 y 65 | Validación al certificar una sesión histórica pendiente. | No aplicable al alcance | Certificación diferida. |

## Pruebas transversales

| RF relacionado | CU | CP/CT | Prueba exacta y evidencia | Resultado observado | Estado | Observaciones |
|---|---|---|---|---|---|---|
| RF-08.3 | CU-08 | CT-01 | `version_work.feature @CU08 @CT01`; `test_parallel_saves_allow_only_one_revision` | Conflicto con revisión anterior y preservación de la versión aceptada. | Verificado | Anexo B p. 81 y Anexo C. |
| RF-05.4 | CU-05 | CT-02 | `cu05_resolver_clasificacion.feature @CT02`; `test_ct_02_concurrent_approvals_create_one_resolution` | Dos aprobaciones equivalentes convergen en la primera alta. | Verificado | Anexo B p. 81. |
| RF-08.1/23.2 | CU-08/23 | CT-03 | `test_assignment_loss_blocks_history_and_high_resolution_is_hidden`; `test_suspended_assignment_blocks_edit_even_with_session` | Se comprueba pérdida de acceso en lectura o escritura con estado vigente. | Parcial | El cambio de sensibilidad por operación funcional queda diferido con CU-13. |
| RF-08.6/23.4 | CU-08/23 | CT-04 | `test_tag_permissions_and_previous_snapshot`; `test_postgresql_rejects_rewriting_saved_revisions` | Revisión anterior conservada, incluso cuando se aplican etiquetas nuevas. | Parcial | Autorización de corrección, recertificación y estadísticas diferidas. |
| RF-23.4 | CU-23 | CT-05 | Inspección de routers y SRS p. 82 | Sin operación de borrado definitivo de auditoría o certificados. | No aplicable al alcance | Recertificación y conteo de certificados diferidos. |
| — | CU-10/11 | CT-06 | SRS p. 82 | Requiere retirar un envío a certificación. | No aplicable al alcance | |
| RF-08.1/08.2 | CU-08 | CT-07 | `test_version_content.py`; `test_postgresql_rejects_rewriting_saved_revisions` | Se limpia el voto vigente al pasar a Consenso y se preservan revisiones previas. | Verificado | Política unitaria y protección persistente. |
| RF-02.3 | CU-02/20 | CT-08 | `test_task_required_even_for_direction_and_deactivation_denies_save` | Cuenta inactiva, tarea suspendida y autoría de revisiones conservada. | Parcial | Comentarios y participación posterior dependen de CU-20. |
| — | CU diferidos | CT-09 | SRS p. 82 | Requiere favoritos y vínculos por fusión. | No aplicable al alcance | |
| RF-08.1 | CU-08 | CT-10 | `test_version_content.py`; SRS p. 82 | El guardado exige motivo cuando el diálogo está No disponible. | Parcial | Falta la aceptación de Dirección dentro del ciclo de certificación. |
| — | CU-09/11 | CT-11 | SRS p. 82 | Requiere preparar, enviar y certificar una revisión propia de Dirección. | No aplicable al alcance | |
| RF-08.1 | CU-08 | CT-12 | `test_version_content.py`; `VersionEditor.test.tsx`; SRS p. 82 | Voto No aplica exige motivo en el borrador. | Parcial | Certificación y exclusión de conteos quedan diferidas. |
| RF-08.4/08.5 | CU-08 | CT-13 | `test_tag_permissions_and_previous_snapshot`; SRS p. 82 | Dirección mantiene catálogo y F1 aplica la etiqueta y guarda. | Parcial | Falta certificar la etiqueta y comprobar los filtros de certificados. |
| RF-16.4 | CU-16 | CT-14 | SRS p. 82 | Falta medir el conteo sin duplicar una resolución con posturas superpuestas. | No aplicable al alcance | Depende de estadísticas de contenido certificado. |
