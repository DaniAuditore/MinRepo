# Matriz de trazabilidad del Foro 08

A1 corresponde a la [estrategia híbrida](estrategia-integracion.md). Cada fila concreta A2 (diseño), A3 (prueba, estado y efectos) y A4 (evidencia). Los RF y CU proceden de la [matriz interna](../traceability/avance-02.md). Los originales del SRS y la pauta no están en este checkout. Su correspondencia primaria queda sin reverificar.

| ID | Requisito y uso | Camino | Integración real | Doble o intervención | Respuesta | PostgreSQL | Efecto | Función en test_flows.py | Evidencia | Estado |
|---|---|---|---|---|---|---|---|---|---|---|
| IT-01 | RF-01 · CU-01 | Correcto | Identidad ↔ sesiones de PostgreSQL | Ninguno | 200, D1 y /me | Una sesión vinculada, 8 h | Cookie utilizable | `test_it01_login` | JUnit · IT-01 | Diseñado |
| IT-02 | RF-01 · CU-01, fallo técnico | Error | Identidad ↔ sesiones de PostgreSQL | Fallo diferido real en BD | 500 genérico | Rollback, cero sesiones | Sin cookie ni evento | `test_it02_rollback` | JUnit · IT-02 | Diseñado |
| IT-03 | RF-05 · CU-05 | Correcto | Clasificación ↔ resoluciones y versiones | Ninguno | 200, ID y estado | Decisión, resolución y versión únicas | Revisión 1 y tres eventos | `test_it03_approve` | JUnit · IT-03 | Diseñado |
| IT-04 | RF-05 · CU-05, reintento | Error | Clasificación ↔ resoluciones y versiones | Ninguno | 409, otros datos | Decisión alta y enlaces intactos | Sin duplicar revisión ni eventos | `test_it04_conflicting_approval` | JUnit · IT-04 | Diseñado |
| IT-05 | RF-08 · CU-08 | Correcto | Tareas ↔ revisiones de versión | Ninguno | 200, revisión 2 de F1 | Historial 1 y 2, tarea intacta | Evento con antes y después | `test_it05_edit` | JUnit · IT-05 | Diseñado |
| IT-06 | RF-08 · CU-08 | Error | Tareas ↔ revisiones de versión | Ninguno | 409, recarga requerida | Conserva revisión 2 de F1 | Tareas y auditoría intactas | `test_it06_stale_edit` | JUnit · IT-06 | Diseñado |
| IT-07 | RF-07 · CU-07 | Correcto | Resoluciones ↔ períodos y sesiones CDH | Ninguno | 201, ID y S24 | S24 y S25 sin sobrescritura | Revisión 1 y evento | `test_it07_period` | JUnit · IT-07 | Diseñado |
| IT-08 | RF-07 · CU-07 | Error | Resoluciones ↔ períodos y sesiones CDH | Ninguno | 409, período duplicado | Una versión y una revisión | Sin evento nuevo | `test_it08_duplicate_period` | JUnit · IT-08 | Diseñado |

Todos los casos pasan por FastAPI, el servicio real y PostgreSQL. Identidad usa `identity.service` y `identity.store`. La decisión y los períodos pasan por `records.service` y `SqlRecordsStore`. La edición usa `version_service` y `version_store` sobre tareas persistidas por la API. La auditoría comparte la transacción de negocio.
