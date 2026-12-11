# PSMR — Avance 02

**Plataforma de memoria institucional del Consejo de Derechos Humanos**

- Universidad de La Frontera · Proyecto Semestral.
- Equipo: PSMR — completar integrantes y sección desde la nómina del curso antes de exportar.
- Fecha de entrega: 11 de diciembre de 2026.

## 1. Resumen ejecutivo

El avance integra **10 de 24 casos de uso (41,67 %)** sobre PostgreSQL y una interfaz React. Los casos completos cubren identidad y administración de cuentas, clasificación y registro de resoluciones, períodos y revisiones, asignación y cierre de tareas, y auditoría. El catálogo de sesiones CDH (CU-16) permite operar ese flujo, pero no se contabiliza: todavía faltan los conteos autorizados de certificados y las obligaciones dependientes de certificación.

| Alcance | Casos |
|---|---|
| Identidad y cuentas | CU-01, CU-02 |
| Clasificación, registro y períodos | CU-04, CU-05, CU-06, CU-07 |
| Edición y trabajo supervisado | CU-08, CU-18, CU-19 |
| Consulta de trazabilidad | CU-23 |
| Dependencia parcial | CU-16 |

La [matriz](../traceability/avance-02.md) muestra por qué cada CU se cuenta y distingue la preservación de revisiones probada con datos sintéticos de los escenarios de certificación y estadísticas todavía diferidos.

## 2. Arquitectura implementada

```mermaid
flowchart LR
  UI["Navegador · React y TypeScript"] -->|HTTP mismo origen| API["FastAPI · routers y sesión"]
  API --> S["Servicios · identidad, registros, tareas y trazabilidad"]
  S --> SQL["Persistencia SQLAlchemy síncrona"]
  SQL --> DB[("PostgreSQL · esquema Alembic")]
  S --> E["Eventos con la misma transacción"]
  E --> DB
```

El navegador presenta las operaciones, mientras el backend verifica estado de cuenta, sesión, rol y acceso al objeto. Las credenciales se verifican con Argon2id; las sesiones se guardan como digest y se revocan en el servidor. En operaciones de negocio se comprueba la sesión dentro de la transacción y de nuevo antes del commit. Un bloqueo que agota la vigencia de la sesión provoca rollback.

Una resolución tiene períodos y cada período conserva revisiones inmutables. Una tarea referencia un solo objeto y un responsable. Desactivar una cuenta suspende trabajo abierto, revoca sesiones y registra auditoría atómicamente. Cerrar una tarea no modifica el estado de certificación. Las consultas de historial se filtran con acceso vigente.

## 3. Evidencias BDD y ciclos TDD

| Comportamiento | RED | GREEN | BDD asociado |
|---|---|---|---|
| Sesiones y administración | `d03e254` | `45c4422` | `@CU02 @CP02_02`, protección de última Dirección |
| Clasificación y alta por decisión | `45f6abb` | `5085c87` | `@CU05 @CT02`, aprobación idempotente |
| Edición asignada | `5b337bc` | `ce57d7e` | `@CU08 @CT01`, rechazo de guardado sobre revisión previa |
| Reporte y revisión de tareas | `c186f3e` | `ae82511` | `@CU19 @CP19_01`, reporte sin cierre automático |
| Trazabilidad autorizada | `22d9ffd` | `2d5bec0` | `@CU23`, historial permitido sin auditoría global |

En `version_work.feature`, F1 y F2 abren la misma revisión, F1 guarda y luego F2 intenta escribir desde la revisión anterior. El paso de Pytest-BDD envía el `PUT` real autenticado; el último paso consulta PostgreSQL para verificar `r1` y `r2`, y que el resumen de F1 permanece. La versión concurrente de esta prueba usa dos conexiones y comprueba un guardado y un 409.

La suite registró **29 escenarios aprobados**, de los cuales 28 son de negocio. Véanse [Gherkin y glue](../../evidence/bdd/recovery.md), [TDD de identidad](../../evidence/tdd/f01-identity.md), [F02/F03](../../evidence/tdd/f02-f03-records.md) y [TDD consolidado](../../evidence/tdd/recovery-integration.md).

## 4. Pruebas unitarias y cobertura

| Componente | Unitarias | Líneas | Ramas |
|---|---:|---:|---:|
| Python | 125 | 73,77 % | 54,12 % |
| React/TypeScript | 36 | 86,01 % | 74,36 % |

```sh
uv run --project backend --locked pytest backend/tests/unit --cov=backend/app --cov-config=backend/pyproject.toml --cov-branch --cov-report=xml:backend/coverage.xml
npm --prefix frontend run coverage
```

Las líneas superan el 70 % en ambos componentes. Las ramas de backend quedan bajo el 70 % recomendado; la deuda se mantiene visible. Las comprobaciones de orden de bloqueos, rollback y restricciones que requieren PostgreSQL se reportan separadas, y no se excluyeron archivos de aplicación del cálculo. El detalle reproducible está en [cobertura](../../evidence/coverage/recovery.md).

## 5. Pruebas de integración

**68 pruebas de integración** y **29 BDD** con PostgreSQL 17.12 aislado; **222 aprobadas** al ejecutar todo el backend, incluyendo unitarias. El head único `0008_immutable_revisions` añade una guarda SQL que rechaza modificación o borrado de revisiones. La suite prueba migraciones, restricciones y casos HTTP con persistencia real.

```sh
cd backend
uv run --locked alembic heads
uv run --locked pytest tests/integration -q -rs
uv run --locked pytest tests/bdd -q -rs
```

Ejemplos: CP-02-04 va desde el guardado con la cuenta activa hasta la suspensión y el rechazo posterior; la regresión de expiración espera un bloqueo real y verifica rollback de datos y auditoría; la regresión de trazabilidad comprueba pérdida de visibilidad después del cierre o de cambiar sensibilidad. [Evidencia de integración](../../evidence/integration/recovery.md).

## 6. Resultados SonarQube

El análisis de `2730c46` compara con el análisis F00 de `afd9cea` e importa el Cobertura XML de Python y LCOV de TypeScript.

| Métrica | Resultado |
|---|---|
| Calidad del código nuevo | 73,5 % de cobertura y 0,34 % de duplicación |
| Global | 73,6 % de cobertura, 0,7 % de duplicación |
| Hallazgos abiertos | 0 bugs, 0 vulnerabilidades, 0 Code Smells, 0 Blocker/Critical |
| Ratings y deuda | A en fiabilidad, seguridad y mantenibilidad; deuda 0 min según Sonar |
| Quality Gate | No aprobado: cobertura nueva de 73,5 % frente al 80 % configurado. Supera el 70 % de la rúbrica. |

La primera pasada detectó cinco Blocker en pruebas de interfaz y un Major en la política de sensibilidad. Se corrigieron y verificaron en un segundo análisis sin cambiar el umbral ni la referencia. [Exportación sanitizada y enlace al dashboard](../../evidence/sonarqube/avance-02.md).

## 7. Deuda técnica y siguientes acciones

| Prioridad | Acción |
|---|---|
| Alta | Completar el ciclo de certificación y sus pruebas de conservación y reemplazo del certificado (CT-04/05); después implementar conteos certificados de CU-16. |
| Alta | Profundizar cobertura unitaria de los flujos alternativos de autorización, plazos y estados sin mezclar las suites de integración. |
| Media | Integrar pruebas de navegador reproducibles para tareas, edición y auditoría; conservar la regresión PostgreSQL para concurrencia. |
| Media | Completar reclasificación, recuperación y métricas de carga previstas por el SRS cuando correspondan al alcance siguiente. |

## 8. Conclusiones

El alcance funcional supera el 40 % de la rúbrica, con trazabilidad y pruebas ejecutables. El denominador sigue siendo 24 y CU-16 no se contó. La protección de revisiones y la separación entre cerrar trabajo y certificar contenido mantienen los límites de los casos implementados.

## 9. Referencias y anexos

- PSMR-SRS rev. 1.2, 25/09/2026, pp. 10–19, anexos A–D; fuente local privada.
- Rúbrica oficial Avance 02, secciones ii–iv; fuente local privada. [Inventario de fuentes](../requirements/source-inventory.md).
- [Rama de entrega `team/recovery-integration`](https://github.com/DaniAuditore/MinRepo/tree/team/recovery-integration) · [CI de la rama](https://github.com/DaniAuditore/MinRepo/actions?query=branch%3Ateam%2Frecovery-integration) · [instrucciones](../../README.md).
- [Guion de video](avance-02-video.md). El borrador se debe exportar a PDF de máximo 30 páginas, y adjuntar el enlace del video cuando esté grabado.
