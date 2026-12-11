# Seguridad e integridad comprobadas en F11

11/12/2026 · `36a965bd440147876713c952db21df925fe08481` · pruebas Pytest y Edge contra datos sintéticos. Comandos y salidas en [registro](commands.md).

| Superficie | Evidencia nueva | Alcance |
|---|---|---|
| Credenciales y cookies | `test_bootstrap_has_local_provenance_and_only_runs_once`, `test_session_lifecycle_and_generic_denials` y unitarias de credenciales: Argon2id, digest y plazo, `Secure`/`HttpOnly`/`SameSite`, sin dominio. Browser con HTTP loopback configurado y sesión real. | No se hizo despliegue HTTPS público. |
| CSRF y origen | `test_csrf_expiry_and_redacted_validation`: origen ausente, cabecera ausente, `null`, origen distinto y validación redactada. | Revisado el guard común; no se recorrió el producto cartesiano de rutas y orígenes. |
| Rol, UUID y sensibilidad | `test_consultation_filters_by_role_and_sensitivity`, `test_assignment_loss_blocks_history_and_high_resolution_is_hidden` y `test_global_filters_and_authorized_resolution_history`. | Hallazgo corregido: respuesta uniforme para historial de resolución inaccesible o ausente. |
| Sesión y ciclo de cuenta | `test_two_self_deactivations_leave_one_active_director`, prueba de bloqueo con expiración y [revocación en Edge](browser-results.md). | Registro de autoría anterior conservado; el alcance no incluye comentarios. |
| Transacciones | `test_failed_session_commit_changes_neither_cookie_nor_server_state`, `test_failure_before_commit_leaves_no_partial_registration`, pruebas con dos conexiones de guardado, aprobación y progreso. | Concurrencia y rollback en operaciones concretas; no se ensayaron todas las intercalaciones posibles de cierre, guardado y suspensión. |
| PostgreSQL | [Migraciones](migration-results.md) e integración de versiones/tareas. | Restricciones, snapshots inmutables y unicidad de avances. |
| Artefactos | Revisión dirigida de nombres de archivos versionados, diff, JUnit, JSON y capturas; credenciales generadas fuera del checkout. | No sustituye un análisis exhaustivo de secretos ni una auditoría externa. |

El gate de Sonar y cero incidencias abiertas son evidencia complementaria. La edición Community informa en el dashboard que su análisis de seguridad es limitado.
