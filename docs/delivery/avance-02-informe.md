# PSMR — Avance 02

**Plataforma de memoria institucional del Consejo de Derechos Humanos**

- Universidad de La Frontera · Proyecto Semestral.
- Equipo consignado en la revisión 1.2 del SRS: Daniel Opazo, Nicolas Toledo, Martin Zuñiga, Esteban Massa y Joaquin Aravena.
- Sección del curso pendiente de confirmación con la nómina o pauta oficial.
- Fecha de entrega: 11 de diciembre de 2026.
- Revisión funcional y de SonarQube: `ac51229eb51b9003773e923dc769ea585b880e6a`.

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

El avance acredita localmente **10 de 24 casos completos (41,67 %)** sobre PostgreSQL y React, por encima del mínimo de 40 %. F12 completa CU-08 al comprobar que crear una etiqueta y editar la copia de trabajo preservan la certificación vigente (CP-08-04/05). CU-16 opera el calendario y queda parcial por los conteos autorizados de certificados.

| Alcance | Casos |
|---|---|
| Identidad y cuentas | CU-01, CU-02 |
| Clasificación, registro y períodos | CU-04, CU-05, CU-06, CU-07 |
| Edición y trabajo supervisado | CU-08, CU-18, CU-19 |
| Consulta de trazabilidad | CU-23 |
| Aceptación parcial | CU-16 |

La [matriz](../traceability/avance-02.md) distingue una revisión ordinaria, una certificación sintética persistida mediante fixture y el flujo de certificación, todavía diferido. Los datos de ensayo no proceden de un sistema institucional.

F12 acredita **43/43 CP de alcance**, frente a los 41 aprobados y 2 parciales de F11. Los cuatro CP ejecutables de CU-16 se aprueban aparte; el quinto permanece diferido. De los 14 CT, CT-01, CT-02 y CT-07 se aprobaron; CT-03/04/08/10/12/13 quedaron parciales; CT-05/06/09/11/14 siguen diferidos. [Cierre F12](../../evidence/f12/README.md) · [Antecedente documental F11](../traceability/aceptacion-local-f11.md).

El SRS se comprobó por revisión, número de páginas y SHA-256. La pauta oficial se consultó en el checkout original y su SHA-256 coincide con el [inventario de fuentes](../requirements/source-inventory.md).

## 2. Arquitectura implementada

![Arquitectura real de la aplicación](arquitectura-avance-02.svg)

El navegador presenta las operaciones, mientras el backend verifica estado de cuenta, sesión, rol y acceso al objeto. Las credenciales se verifican con Argon2id; las sesiones se guardan como digest y se revocan en el servidor. En operaciones de negocio se comprueba la sesión dentro de la transacción y de nuevo antes del commit. Un bloqueo que agota la vigencia de la sesión provoca rollback.

Una resolución tiene períodos y cada período conserva revisiones inmutables. En F12, un envío fija una revisión, un certificado fija el envío de la misma versión y el contexto C/E, y la versión referencia como máximo un certificado vigente independiente de la última copia de trabajo. Una tarea referencia un solo objeto y un responsable. Desactivar una cuenta suspende trabajo abierto, revoca sesiones y registra auditoría atómicamente. Cerrar una tarea no modifica el estado de certificación. Las consultas de historial se filtran con acceso vigente.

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
| Preservación de la certificación previa (F12) | `891ba01` | `ac51229` | `@CU08 @CP08_04` y `@CU08 @CP08_05` sobre autenticación, API y PostgreSQL reales |

En `version_work.feature`, F1 y F2 abren la misma revisión, F1 guarda y luego F2 intenta escribir desde la revisión anterior. El paso de Pytest-BDD envía el `PUT` real autenticado; el último paso consulta PostgreSQL para verificar `r1` y `r2`, y que el resumen de F1 permanece. La versión concurrente de esta prueba usa dos conexiones y comprueba un guardado y un 409.

La suite F12 registró **34 escenarios aprobados**, 33 de negocio. En CU-08 se ejecutan los seis CP: la fixture de CP-08-04/05 prepara envío, certificado y revisión histórica sobre el esquema de producción; los pasos ejecutan el catálogo y el guardado reales. [RED/GREEN F12](../../evidence/tdd/f12-certified-work.md) · [Gherkin y glue](../../evidence/bdd/recovery.md) · [TDD consolidado](../../evidence/tdd/recovery-integration.md).

**Ciclo F10, avances de tarea.** Dos sesiones del mismo responsable enviaban simultáneamente una nota identificada como la misma operación. El RED encontró dos eventos. El GREEN conserva uno y devuelve estados 201 y 200. La prueba de interfaz simula una respuesta perdida y comprueba que se conserva la clave hasta confirmar. El caso crítico puede ejecutarse en unos segundos sobre la base aislada. [Pruebas, comandos y resultados](../../evidence/tdd/release-hardening.md).

**Ciclo F10, altas y aprobaciones.** La regresión obtuvo 200 al cambiar datos del comando repetido, aunque el registro persistido conservaba los anteriores. La corrección compara la solicitud repetida con la decisión y el período persistidos. Las repeticiones equivalentes continúan recuperando el resultado.

**Ciclos F11.** El RED de avances observó dos claves tras simular pérdida de la respuesta y recarga. GREEN conservó el UUID por cuenta y tarea; el REFACTOR `9db15d1` reunió la limpieza de clave y estado, con diez pruebas dirigidas antes y después. En trazabilidad, CP-23-03 encontró mensajes distintos para dos denegaciones 404; GREEN normalizó la respuesta y la pasada dirigida dio 42 aprobadas. `9b49c3a` es una contribución histórica de una rama no integrada: queda fuera de la evidencia de refactor incorporado. [Registro TDD F11](../../evidence/tdd/f11-local.md).

## 4. Pruebas unitarias y cobertura

| Componente | Unitarias F12 | Líneas F12 | Ramas F12 |
|---|---:|---:|---:|
| Python | 162 | 85,05 % | 80,91 % |
| React/TypeScript | 46 | 91,65 % | 78,95 % |

![Antecedente de cobertura unitaria F10 y F11](cobertura-f11.svg)

```sh
uv run --project backend --locked pytest backend/tests/unit --cov=backend/app --cov-config=backend/pyproject.toml --cov-branch --cov-report=xml:backend/coverage.xml
npm --prefix frontend run coverage
```

Los dos componentes superan el 70 % en líneas y ramas según contadores separados. Las cifras F12 se regeneraron y coinciden con F11. Los repositorios e invariantes transaccionales se ejercitan en PostgreSQL. [Ejecución F12](../../evidence/f12/README.md) · [Comparación histórica F11](../../evidence/final-validation/coverage-comparison.md).

| Módulo seleccionado | Líneas (F10 / F11 si corresponde) | Ramas (F10 / F11 si corresponde) |
|---|---:|---:|
| Backend: identidad | 77,97 % | 75,00 % |
| Backend: registros | 86,76 % | 84,09 % |
| Backend: tareas | 78,06 % | 74,29 % |
| Backend: trazabilidad | 60,78 % / 86,54 % | 26,19 % / 76,19 % |
| Frontend: registros | 97,57 % | 81,63 % |
| Frontend: trazabilidad | 87,50 % | 70,83 % |

## 5. Pruebas de integración

**78 pruebas de integración** y **34 BDD** con PostgreSQL 17.12 aislado. Con las unitarias, **274 backend** y **46 frontend**, **320 aprobadas**. El head único `0010_certified_history` se probó desde base vacía y desde `0009` con datos previos. Las claves compuestas impiden referencias cruzadas; las guardas preservan envíos, certificados y revisiones. [Migraciones e integración F12](../../evidence/f12/README.md).

```sh
cd backend
uv run --locked alembic heads
uv run --locked pytest tests/integration -q -rs
uv run --locked pytest tests/bdd -q -rs
```

CP-02-04 parte de un guardado autorizado y comprueba suspensión, rechazo tras desactivar y conservación de la autoría. La expiración durante un bloqueo produce rollback de datos y auditoría. El historial pierde visibilidad al terminar la asignación o cambiar la sensibilidad usada en la preparación de la prueba. [Evidencia de integración F10](../../evidence/integration/release-hardening.md).

En una base sintética distinta de la de pruebas, Edge comprobó el catálogo y el guardado de una versión asignada a Funcionario. El recorrido de los demás componentes queda documentado en [F11](../../evidence/final-validation/browser-results.md). [Capturas F12](../../evidence/f12/README.md).

## 6. Resultados SonarQube

El análisis F12 `683217fa-52b8-436a-8e2e-3ee4c1522bb3` de `ac51229` importó XML de cobertura de Python y LCOV de TypeScript regenerados. La línea base sigue siendo el análisis F00 original de `afd9cea`, en `SPECIFIC_ANALYSIS`, con el mismo gate. [Dashboard y exportaciones JSON](../../evidence/sonarqube/f12-local/README.md).

| Métrica | Resultado |
|---|---|
| Calidad del código nuevo | 84,5 % de cobertura (85,9 % líneas / 80,0 % ramas) y 0,29172 % de duplicación |
| Global | 84,5 % de cobertura (86,0 % líneas / 79,9 % ramas), 0,6 % de duplicación |
| Hallazgos abiertos | 0 bugs, 0 vulnerabilidades, 0 Code Smells, 0 Security Hotspots, 0 Blocker/Critical |
| Ratings y deuda | A en fiabilidad, seguridad y mantenibilidad; deuda 0 min según Sonar |
| Quality Gate | Aprobado, 84,5 % de cobertura nueva frente al umbral configurado de 80 %. |

F12 conserva cero hallazgos abiertos y supera el umbral configurado. No se amplió la meta interna de cobertura. Sonar Community tiene alcance de seguridad limitado. [Historial F11](../../evidence/sonarqube/f11-local/README.md).

## 7. Deuda técnica y siguientes acciones

| Estado | Evidencia y acción |
|---|---|
| Resuelta | Avances duplicados tras recarga en la misma pestaña, denegaciones de historial inconsistentes, deprecación del transporte de TestClient y ESLint fuera de soporte. |
| Aceptada | Ramas de interfaz 78,95 %, Sonar nuevo 84,5 %. Reforzar asignación e identidad; mantener los denominadores. |
| Diferida | Certificación, reclasificación, comentarios y estadísticas. Los CT que dependen de esos flujos se retoman en el alcance autorizado. |
| Pendiente de entrega | Confirmar sección académica, revisar PDF y grabar el video de hasta cinco minutos. |

## 8. Conclusiones

F12 acredita localmente **10/24 CU y 43/43 CP de alcance**. La preservación de la certificación previa hizo posible cerrar CU-08. CU-16, CT-04 y CT-13 quedan parciales; los flujos de certificación y los conteos autorizados se conservan para una fase posterior. Los resultados quedan vinculados al SHA funcional y a la rama candidata.

## 9. Referencias y anexos

- PSMR-SRS rev. 1.2, 25/09/2026, pp. 10–19, anexos A–D; fuente local privada.
- Rúbrica oficial Avance 02, secciones ii–iv; fuente local privada. [Inventario de fuentes](../requirements/source-inventory.md).
- [Rama `team/final-validation`](https://github.com/DaniAuditore/MinRepo/tree/team/final-validation) · [revisión de código verificada](https://github.com/DaniAuditore/MinRepo/commit/ac51229eb51b9003773e923dc769ea585b880e6a) · [CI de la rama](https://github.com/DaniAuditore/MinRepo/actions?query=branch%3Ateam%2Ffinal-validation) · [instrucciones](../../README.md).
- [Guion de video](avance-02-video.md). Grabar la ejecución local y enlazar el video antes de enviar.
