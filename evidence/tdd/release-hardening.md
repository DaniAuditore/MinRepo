# F10 — evidencia de idempotencia de avances

## RED — CU-18, RF-18.3/18.4 y CP-18-01 paso 4

SRS 1.2, pp. 17, 46 y 73. El flujo alternativo de CU-18 exige que una respuesta incierta pueda consultarse o repetirse con la misma identidad sin duplicar efectos. La regresión adicional conserva el CP oficial y comprueba el resultado en un PostgreSQL aislado.

| Desde | Comando | Resultado observado antes de la corrección |
|---|---|---|
| `backend` | `uv run --locked pytest -q tests/integration/test_tasks.py::test_concurrent_progress_retry_persists_one_event` | 1 fallida. Dos sesiones del mismo responsable enviaron una nota con la misma clave y quedaron dos eventos `task.progress` en lugar de uno. |
| raíz | `npm --prefix frontend run test -- --run tests/TasksView.test.tsx` | 1 fallida, 3 aprobadas. Después de simular la pérdida de conexión, la primera petición y el reintento carecían de clave. |

## GREEN — `b3a55e7` identifica el RED

La clave UUID viaja en `Idempotency-Key` para conservar el cuerpo de la petición. Se verifica con la cuenta activa, el responsable y el ámbito de la tarea antes de leer un avance anterior. La fila de tarea serializa las operaciones concurrentes y el índice único de `0009_task_progress_key` protege la combinación tarea, actor y clave. El mismo evento conserva la nota y la identidad de operación. El reintento idéntico devuelve el estado vigente con HTTP 200 y un nuevo avance devuelve 201. La reutilización con una nota distinta devuelve 409.

| Desde | Comando | Resultado observado |
|---|---|---|
| `backend` | `uv run --locked pytest tests/integration/test_migration.py tests/integration/test_tasks.py tests/integration/test_task_review.py tests/bdd/steps/test_cu18_tasks.py -q` | 11 aprobadas. Un evento tras dos peticiones concurrentes, rechazo fuera del actor autorizado, dos eventos con claves distintas, reintento después de informar término y migración desde 0008 con auditoría previa conservada. |
| raíz | `npm --prefix frontend run test -- --run tests/TasksView.test.tsx` | 4 aprobadas. Tras una conexión incierta, la clave se conserva hasta confirmar la operación. Un nuevo avance con la misma nota usa una clave distinta. |

React conserva las claves pendientes mientras la vista está montada. Si se recarga la aplicación o se vuelve a entrar a Tareas, se debe consultar el historial antes de volver a enviar una nota cuyo resultado sea incierto.

## RED — CU-05 y CU-06, RF-05.4/06.1, CT-02 y CP-06-01

Desde `backend`, `uv run --locked pytest -q tests/integration/test_records_direct.py::test_retry_with_same_key_does_not_duplicate tests/integration/test_records_intake.py::test_ct_02_repeated_approval_returns_the_same_registration` produjo **2 fallidas** sobre PostgreSQL aislado. Reusar la clave del alta con otro nombre y repetir una aprobación con otra sensibilidad devolvían 200 como si se hubieran aplicado. Las pruebas esperan 409 y verifican la primera decisión, alta y período. El caso de alta agrega previamente un período anterior para distinguir el período original del primero que se muestra en la lista.

## GREEN — `d5973a8` identifica el RED

El servicio compara el alta con sus campos y su período inicial. La aprobación se contrasta con la decisión persistida, incluidos su sensibilidad y período. Una repetición equivalente todavía devuelve el alta anterior aunque existan otros períodos. Un cambio válido en los datos devuelve 409, sin alta ni decisión adicionales.

Desde `backend`, `uv run --locked pytest -q tests/integration/test_records_direct.py tests/integration/test_records_intake.py tests/unit/test_records_direct_service.py tests/unit/test_records_intake_service.py tests/bdd/steps/test_cu05_resolver_clasificacion.py tests/bdd/steps/test_cu06_crear_resolucion.py` produjo **63 aprobadas**, incluida la aprobación simultánea de dos cuentas de Dirección. Tras reforzar sus aserciones, las dos suites unitarias dirigidas aprobaron **32 pruebas**.
