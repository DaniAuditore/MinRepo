# PSMR — Avance 02

**Plataforma de memoria institucional del Consejo de Derechos Humanos**

- Universidad de La Frontera · Proyecto Semestral.
- Equipo consignado en la revisión 1.2 del SRS: Daniel Opazo, Nicolas Toledo, Martin Zuñiga, Esteban Massa y Joaquin Aravena.
- Sección del curso pendiente de confirmación con la nómina o pauta oficial.
- Fecha de entrega: 11 de diciembre de 2026.
- Revisión funcional y de SonarQube: `36a965bd440147876713c952db21df925fe08481`.

## Índice

1. Resumen ejecutivo y alcance
2. Arquitectura implementada
3. Evidencias BDD y ciclos TDD
4. Pruebas unitarias y cobertura
5. Pruebas de integración y demostración
6. Resultados SonarQube
7. Deuda técnica y siguientes acciones
8. Conclusiones
9. Referencias y anexos

## 1. Resumen ejecutivo

El avance implementa flujos de diez casos de uso sobre PostgreSQL y React. F11 acredita **9 de 24 casos completos (37,50 %)**: en CU-08 operan los borradores y etiquetas, pero faltó comprobar que un certificado real permanece intacto (CP-08-04/05). CU-16 tampoco se contabiliza: opera el calendario, sin conteos autorizados de certificados.

| Alcance | Casos |
|---|---|
| Identidad y cuentas | CU-01, CU-02 |
| Clasificación, registro y períodos | CU-04, CU-05, CU-06, CU-07 |
| Trabajo supervisado | CU-18, CU-19 |
| Consulta de trazabilidad | CU-23 |
| Aceptación parcial | CU-08, CU-16 |

La [matriz](../traceability/avance-02.md) muestra por qué cada CU se cuenta y distingue la preservación de revisiones probada con datos sintéticos de los escenarios de certificación y estadísticas todavía diferidos.

F11 contrastó y ejecutó los **43 CP**, con **41 aprobados y 2 parciales**. Los cuatro CP ejecutables de CU-16 aprobaron aparte; el quinto permanece diferido. De los 14 CT, CT-01, CT-02 y CT-07 se aprobaron; CT-03/04/08/10/12/13 quedaron parciales; CT-05/06/09/11/14 siguen diferidos. [Matriz con páginas y resultados](../traceability/aceptacion-local-f11.md) · [Contraste de la pauta](cumplimiento-avance-02.md).

El SRS se comprobó por revisión, número de páginas y SHA-256. La pauta oficial se consultó en el checkout original y su SHA-256 coincide con el [inventario de fuentes](../requirements/source-inventory.md).

## 2. Arquitectura implementada

![Arquitectura real de la aplicación](arquitectura-avance-02.svg)

El navegador presenta las operaciones, mientras el backend verifica estado de cuenta, sesión, rol y acceso al objeto. Las credenciales se verifican con Argon2id; las sesiones se guardan como digest y se revocan en el servidor. En operaciones de negocio se comprueba la sesión dentro de la transacción y de nuevo antes del commit. Un bloqueo que agota la vigencia de la sesión provoca rollback.

Una resolución tiene períodos y cada período conserva revisiones inmutables. Una tarea referencia un solo objeto y un responsable. Desactivar una cuenta suspende trabajo abierto, revoca sesiones y registra auditoría atómicamente. Cerrar una tarea no modifica el estado de certificación. Las consultas de historial se filtran con acceso vigente.

| Componente | Responsabilidad comprobada |
|---|---|
| React y cliente HTTP | Mantener el estado de formularios, enviar mutaciones del mismo origen y presentar las denegaciones y conflictos del servidor. |
| Routers FastAPI | Validar los datos que llegan del navegador y traducir errores del dominio a respuestas HTTP. |
| Autenticación y autorización | Comprobar la cookie, el origen, la cabecera de aplicación y el acceso al objeto con el estado vigente. |
| Servicios | Ejecutar la decisión del caso de uso y ordenar las escrituras dentro de la transacción. |
| PostgreSQL | Aplicar claves de período, restricciones de integridad, inmutabilidad de revisiones y unicidad de avances por operación. |
| Calidad | Ejecutar unitarias sin base, comprobar persistencia con PostgreSQL y analizar código con SonarQube e informes unitarios. |

La aplicación usa un backend modular con repositorios síncronos. El orden cuenta → sesión → objeto conserva la consistencia cuando una operación espera un bloqueo. En F10, el avance reutiliza la fila de tarea como punto de serialización y almacena la clave en el mismo evento que registra la nota. [ADR de transacciones](../adr/007-identity-transactions.md).

## 3. Evidencias BDD y ciclos TDD

| Comportamiento | RED | GREEN | BDD asociado |
|---|---|---|---|
| Sesiones y administración | `d03e254` | `45c4422` | `@CU02 @CP02_02`, protección de última Dirección |
| Clasificación y alta por decisión | `45f6abb` | `5085c87` | `@CU05 @CT02`, aprobación idempotente |
| Edición asignada | `5b337bc` | `ce57d7e` | `@CU08 @CT01`, rechazo de guardado sobre revisión previa |
| Reporte y revisión de tareas | `c186f3e` | `ae82511` | `@CU19 @CP19_01`, reporte sin cierre automático |
| Trazabilidad autorizada | `22d9ffd` | `2d5bec0` | `@CU23`, historial permitido sin auditoría global |
| Avances sin duplicación | `b3a55e7` | `a7554a1` | `@CU18 @CP18_01`, complementado por regresión concurrente |
| Reintentos de altas y aprobaciones | `d5973a8` | `1af68dc` | `@CU05 @CT02`, complementado por variantes con otros datos |
| Reintento de avance tras recarga (F11) | `e645753` | `ab6e326` | `@CU18 @CP18_01`, complementado por Vitest y Edge |
| Historial inaccesible indistinguible de ausente (F11) | `4941574` | `2728c3e` | `@CU23`, complementado por integración de CP-23-03 |

En `version_work.feature`, F1 y F2 abren la misma revisión, F1 guarda y luego F2 intenta escribir desde la revisión anterior. El paso de Pytest-BDD envía el `PUT` real autenticado; el último paso consulta PostgreSQL para verificar `r1` y `r2`, y que el resumen de F1 permanece. La versión concurrente de esta prueba usa dos conexiones y comprueba un guardado y un 409.

La suite registró **29 escenarios aprobados**, de los cuales 28 son de negocio. Véanse [Gherkin y glue](../../evidence/bdd/recovery.md), [TDD de identidad](../../evidence/tdd/f01-identity.md), [F02/F03](../../evidence/tdd/f02-f03-records.md) y [TDD consolidado](../../evidence/tdd/recovery-integration.md).

**Ciclo F10, avances de tarea.** Dos sesiones del mismo responsable enviaban simultáneamente una nota identificada como la misma operación. El RED encontró dos eventos. El GREEN conserva uno y devuelve estados 201 y 200. La prueba de interfaz simula una respuesta perdida y comprueba que se conserva la clave hasta confirmar. El caso crítico puede ejecutarse en unos segundos sobre la base aislada. [Pruebas, comandos y resultados](../../evidence/tdd/release-hardening.md).

**Ciclo F10, altas y aprobaciones.** La regresión obtuvo 200 al cambiar datos del comando repetido, aunque el registro persistido conservaba los anteriores. La corrección compara la solicitud repetida con la decisión y el período persistidos. Las repeticiones equivalentes continúan recuperando el resultado.

**Ciclos F11.** El RED de avances observó dos claves tras simular pérdida de la respuesta y recarga. GREEN conservó el UUID por cuenta y tarea; el REFACTOR `9db15d1` reunió la limpieza de clave y estado, con diez pruebas dirigidas antes y después. En trazabilidad, CP-23-03 encontró mensajes distintos para dos denegaciones 404; GREEN normalizó la respuesta y la pasada dirigida dio 42 aprobadas. `9b49c3a` es una contribución histórica de una rama no integrada: queda fuera de la evidencia de refactor incorporado. [Registro TDD F11](../../evidence/tdd/f11-local.md).

## 4. Pruebas unitarias y cobertura

| Componente | Unitarias F10 → F11 | Líneas F10 → F11 | Ramas F10 → F11 |
|---|---:|---:|---:|
| Python | 139 → 162 | 82,63 → 85,05 % | 75,00 → 80,91 % |
| React/TypeScript | 40 → 46 | 91,72 → 91,65 % | 78,07 → 78,95 % |

![Comparación de cobertura unitaria F10 y F11](cobertura-f11.svg)

```sh
uv run --project backend --locked pytest backend/tests/unit --cov=backend/app --cov-config=backend/pyproject.toml --cov-branch --cov-report=xml:backend/coverage.xml
npm --prefix frontend run coverage
```

Los dos componentes superan el 70 % en líneas y ramas según contadores separados. Backend cumple ambas metas ampliadas; frontend cumple líneas y queda en 78,95 % de ramas frente al 80 %. Los repositorios e invariantes transaccionales se ejercitan en PostgreSQL. [Comparación F11](../../evidence/final-validation/coverage-comparison.md).

| Módulo seleccionado | Líneas (F10 / F11 si corresponde) | Ramas (F10 / F11 si corresponde) |
|---|---:|---:|
| Backend: identidad | 77,97 % | 75,00 % |
| Backend: registros | 86,76 % | 84,09 % |
| Backend: tareas | 78,06 % | 74,29 % |
| Backend: trazabilidad | 60,78 % / 86,54 % | 26,19 % / 76,19 % |
| Frontend: registros | 97,57 % | 81,63 % |
| Frontend: trazabilidad | 87,50 % | 70,83 % |

## 5. Pruebas de integración

**72 pruebas de integración** y **29 BDD** con PostgreSQL 17.12 aislado. Con las unitarias, **263 backend** y **46 frontend**, **309 aprobadas** en conjunto. La guarda SQL de `0008_immutable_revisions` rechaza modificación y borrado de revisiones previas. El head único `0009_task_progress_key` conservó la auditoría histórica en el upgrade desde `0008`. [Migraciones F11](../../evidence/final-validation/migration-results.md).

```sh
cd backend
uv run --locked alembic heads
uv run --locked pytest tests/integration -q -rs
uv run --locked pytest tests/bdd -q -rs
```

CP-02-04 parte de un guardado autorizado y comprueba suspensión, rechazo tras desactivar y conservación de la autoría. La expiración durante un bloqueo produce rollback de datos y auditoría. El historial pierde visibilidad al terminar la asignación o cambiar la sensibilidad usada en la preparación de la prueba. [Evidencia de integración F10](../../evidence/integration/release-hardening.md).

En una base sintética distinta, Edge comprobó identidad de cuatro roles, clasificación con devolución, alta y período duplicado, edición, reintento tras recarga, supervisión, revocación y trazabilidad. [Recorridos, capturas y límites](../../evidence/final-validation/browser-results.md).

## 6. Resultados SonarQube

El análisis F11 `fbab05db-f6bc-48c1-952c-b8a62c9123ce` de `36a965b` importó Cobertura XML de Python y LCOV de TypeScript. Se recuperó el análisis F00 original de `afd9cea`; la definición sigue en `SPECIFIC_ANALYSIS`, con el mismo gate. [Dashboard y exportaciones JSON](../../evidence/sonarqube/f11-local/README.md).

| Métrica | Resultado |
|---|---|
| Calidad del código nuevo | 84,5 % de cobertura (85,9 % líneas / 80,0 % ramas) y 0,30468 % de duplicación |
| Global | 84,5 % de cobertura (86,0 % líneas / 79,9 % ramas), 0,6 % de duplicación |
| Hallazgos abiertos | 0 bugs, 0 vulnerabilidades, 0 Code Smells, 0 Security Hotspots, 0 Blocker/Critical |
| Ratings y deuda | A en fiabilidad, seguridad y mantenibilidad; deuda 0 min según Sonar |
| Quality Gate | Aprobado, 84,5 % de cobertura nueva frente al umbral configurado de 80 %. |

F10 tenía 82,5 % de cobertura nueva y 82,4 % global. F11 conserva cero hallazgos abiertos y supera el umbral obligatorio, a 0,5 puntos de la meta interna. Sonar Community tiene alcance de seguridad limitado. [Historial F10](../../evidence/sonarqube/final/README.md).

## 7. Deuda técnica y siguientes acciones

| Estado | Evidencia y acción |
|---|---|
| Resuelta | Avances duplicados tras recarga en la misma pestaña, denegaciones de historial inconsistentes, deprecación del transporte de TestClient y ESLint fuera de soporte. |
| Aceptada | Ramas de interfaz 78,95 %, Sonar nuevo 84,5 %. Reforzar asignación e identidad; mantener los denominadores. |
| Diferida | Certificación, reclasificación, comentarios y estadísticas. Los CT que dependen de esos flujos se retoman en el alcance autorizado. |
| Pendiente de entrega | Confirmar tratamiento de CP-08-04/05 y sección académica, exportar PDF y grabar video de hasta cinco minutos. |

## 8. Conclusiones

F11 ejecutó los diez flujos objetivo, pero acredita 9/24 CU sin reservas. La variante certificada de CU-08 y los conteos de CU-16 siguen pendientes. El candidato técnico cumple regresión, cobertura oficial, CI y calidad local; esos resultados no sustituyen la aceptación pendiente ni los entregables académicos.

## 9. Referencias y anexos

- PSMR-SRS rev. 1.2, 25/09/2026, pp. 10–19, anexos A–D; fuente local privada.
- Rúbrica oficial Avance 02, secciones ii–iv; fuente local privada. [Inventario de fuentes](../requirements/source-inventory.md).
- [Rama `team/final-validation`](https://github.com/DaniAuditore/MinRepo/tree/team/final-validation) · [revisión de código verificada](https://github.com/DaniAuditore/MinRepo/commit/36a965bd440147876713c952db21df925fe08481) · [CI del candidato](https://github.com/DaniAuditore/MinRepo/actions/runs/48807491138) · [instrucciones](../../README.md).
- [Guion de video](avance-02-video.md). Grabar la ejecución local y enlazar el video antes de enviar.
