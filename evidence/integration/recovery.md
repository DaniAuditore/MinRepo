# Integración consolidada — Avance 02

Revisión `2730c46`: **222 pruebas backend aprobadas** en PostgreSQL aislado (125 unitarias, 68 de integración, 29 BDD). Sin fallos ni omisiones en la regresión local. Advertencia preexistente de deprecación del adaptador HTTP de TestClient.

| Límite | Casos verificados |
|---|---|
| Migraciones | Esquema vacío a head `0008_immutable_revisions`; único head, restricciones y downgrade en BD de prueba. `alembic upgrade head --sql` también produjo SQL sin ejecutar. |
| Identidad + HTTP + PostgreSQL | Sesiones por cookie, CSRF, expiración, revocación, dos desactivaciones concurrentes y preservación de la última Dirección. Un trigger diferido fuerza un fallo de commit: no se emite ni se borra una cookie cuando PostgreSQL rechaza la transacción. |
| Clasificación, registro y períodos | Sesión real sin reemplazar autenticación, devolución/corrección, decisión idempotente, alta directa, permisos y agregado de período. Una espera por bloqueo que atraviesa la expiración da 401 y revierte cambios y auditoría. |
| Tareas + versiones | Asignación de un objeto tipado, suspensión por desactivación, dos ediciones concurrentes, catálogo de etiquetas, reportar/devolver/cerrar sin certificar y guardas de `UPDATE`/`DELETE` sobre revisiones. |
| Trazabilidad | Auditoría de Dirección con filtros y cursor; historial de resolución y versiones; se niega tras perder acceso, desactivar la cuenta o aumentar la sensibilidad. |

Con `TEST_DATABASE_URL` apuntando a PostgreSQL 17.12 aislado, desde `backend`:

```sh
uv run --locked alembic heads
uv run --locked pytest tests/integration -q -rs
uv run --locked pytest tests/bdd -q -rs
uv run --locked pytest -q
```

Pruebas de navegador contra la base sintética de desarrollo: inicio/cierre y recuperación de sesión tras recarga; navegación por sesiones, solicitudes y resoluciones con HTTP 200; edición real desde una tarea, cierre propio e historial de la revisión guardada. El navegador no forma parte de las cifras anteriores. Para evidencia original del frente F02/F03, véase [su informe](f02-f03-records.md).
