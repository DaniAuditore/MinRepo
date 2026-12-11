# F10 — evidencia de idempotencia de avances

## RED — CU-18, RF-18.3/18.4 y CP-18-01 paso 4

SRS 1.2, pp. 17, 46 y 73. El flujo alternativo de CU-18 exige que una respuesta incierta pueda consultarse o repetirse con la misma identidad sin duplicar efectos. La regresión adicional conserva el CP oficial y comprueba el resultado en un PostgreSQL aislado.

| Desde | Comando | Resultado observado antes de la corrección |
|---|---|---|
| `backend` | `uv run --locked pytest -q tests/integration/test_tasks.py::test_concurrent_progress_retry_persists_one_event` | 1 fallida. Dos sesiones del mismo responsable enviaron una nota con la misma clave y quedaron dos eventos `task.progress` en lugar de uno. |
| raíz | `npm --prefix frontend run test -- --run tests/TasksView.test.tsx` | 1 fallida, 3 aprobadas. Después de simular la pérdida de conexión, la primera petición y el reintento carecían de clave. |
