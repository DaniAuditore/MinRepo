# Ciclos TDD F11

11/12/2026 · rama `team/final-validation`. Los RED se ejecutaron antes de cambiar producción.

| Requisito | Fase y commit | Comando | Resultado |
|---|---|---|---|
| CU-18 / RF-18.3–4 / CP-18-01 paso 4, pp. 17, 46, 73 | RED `e645753` | `npm.cmd run test -- --run tests/TasksView.test.tsx -t 'committed advance'` desde `frontend` | Salida 1: una fallida, cuatro no seleccionadas. La petición posterior a recarga llevó otro UUID, pese a que el primer efecto se había confirmado en el doble HTTP. |
| CU-18 | GREEN `ab6e326` | `npm.cmd run test -- --run tests/TasksView.test.tsx` | Salida 0: cinco aprobadas. Se conserva UUID tras recarga y se limpia tras confirmar. Edge y PostgreSQL verificaron 201 real, respuesta no entregada, repetición 200 y un único avance. |
| CU-18 | REFACTOR `9db15d1` después de `500c9d8` | `npm.cmd run test -- --run tests/TasksView.test.tsx` | Salida 0: diez aprobadas antes y después. Unifica la limpieza de almacenamiento y estado visible, antes repetida en cuatro ramas. |
| CU-23 / RF-23.2 / CP-23-03, pp. 19, 51, 80 | RED `4941574` | `uv run --locked pytest tests/integration/test_traceability.py::test_assignment_loss_blocks_history_and_high_resolution_is_hidden -q --tb=short` desde `backend` | Salida 1: una fallida. La respuesta de historial inaccesible difería de la de un objeto ausente, aunque ambas fueran 404. |
| CU-23 | GREEN `2728c3e` | `uv run --locked pytest tests/unit/test_traceability_policy.py tests/integration/test_traceability.py tests/integration/test_version_work.py tests/integration/test_task_review.py tests/integration/test_identity.py -q --tb=short` | Salida 0: 42 aprobadas con PostgreSQL. Mensaje uniforme, mismo control de permisos y ninguna lectura de eventos antes de autorizar. |

Los refuerzos `3771b17`, `500c9d8` y `36a965b` prueban decisiones ya correctas; no se presentan como nuevos RED. El commit `9b49c3a` no es ancestro de `4c14e19`; no evidencia un refactor incorporado.
