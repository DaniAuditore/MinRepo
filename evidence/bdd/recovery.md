# BDD ejecutable — Avance 02

`uv run --locked pytest tests/bdd -q -rs`, desde `backend` con PostgreSQL aislado: **29 aprobados** en el código consolidado; 28 escenarios de negocio y uno de infraestructura. El glue ejecuta HTTP, servicios y almacenamiento real. F02/F03 conserva su fixture aislada de identidad, complementada por [integración autenticada sin reemplazar la dependencia](../integration/recovery.md).

| CU | Escenario o archivo | Evidencia de fuente |
|---|---|---|
| CU-01/02 | `identity.feature` | CP-01-01 y texto oficial CP-02-02 del Anexo C |
| CU-04/05 | `cu04_solicitar_clasificacion.feature`, `cu05_resolver_clasificacion.feature` | CP-04-01–04, CP-05-01–06, `@CU05 @CT02` del Anexo C |
| CU-06/07 | `cu06_crear_resolucion.feature`, `cu07_agregar_version.feature` | CP-06-01–03 y CP-07-01–04 |
| CU-08 | `version_work.feature` | Texto oficial `@CU08 @CT01`; CP-08 y concurrencia técnica también en integración |
| CU-18 | `tasks.feature` | CP-18-01; los alternativos se verifican en integración |
| CU-19 | `task_review.feature` | Texto oficial `@CU19 @CP19_01`; devolución, cierre propio y denegaciones también en integración |
| CU-23 | `traceability.feature` | CP-23-02/04; filtros y pérdida de acceso también en integración |
| CU-16 (parcial) | `cu16_sesiones.feature` | CP-16-01–04. No acredita conteos certificados ni CP-09-07. |

Los escenarios están en [`backend/tests/bdd/features`](../../backend/tests/bdd/features) y el glue en [`backend/tests/bdd/steps`](../../backend/tests/bdd/steps). La matriz distingue los CP ejecutados por BDD de los comprobados por otras suites.
