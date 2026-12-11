# PSMR — Avance 02

**Plataforma de memoria institucional del Consejo de Derechos Humanos**

- Universidad de La Frontera · Proyecto Semestral.
- Equipo consignado en la revisión 1.2 del SRS: Daniel Opazo, Nicolas Toledo, Martin Zuñiga, Esteban Massa y Joaquin Aravena.
- Sección del curso pendiente de confirmación con la nómina o pauta oficial.
- Fecha de entrega: 11 de diciembre de 2026.
- Revisión funcional y de SonarQube: `ddc7977e908811eaf27bbd05095ce2d4040f67ff`.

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

El avance integra **10 de 24 casos de uso (41,67 %)** sobre PostgreSQL y una interfaz React. Los casos completos cubren identidad y administración de cuentas, clasificación y registro de resoluciones, períodos y revisiones, asignación y cierre de tareas, y auditoría. El catálogo de sesiones CDH (CU-16) permite operar ese flujo, pero no se contabiliza: todavía faltan los conteos autorizados de certificados y las obligaciones dependientes de certificación.

| Alcance | Casos |
|---|---|
| Identidad y cuentas | CU-01, CU-02 |
| Clasificación, registro y períodos | CU-04, CU-05, CU-06, CU-07 |
| Edición y trabajo supervisado | CU-08, CU-18, CU-19 |
| Consulta de trazabilidad | CU-23 |
| Dependencia parcial | CU-16 |

La [matriz](../traceability/avance-02.md) muestra por qué cada CU se cuenta y distingue la preservación de revisiones probada con datos sintéticos de los escenarios de certificación y estadísticas todavía diferidos.

La auditoría F10 cotejó **43 CP** de los diez CU del avance y cuatro de los cinco CP de la dependencia CU-16. El quinto requiere conteos certificados y permanece pendiente. Los 14 CT se revisaron por aplicabilidad. CT-01, CT-02 y CT-07 tienen evidencia en el alcance actual. CT-03, CT-04, CT-08, CT-10, CT-12 y CT-13 disponen de evidencia parcial. CT-05, CT-06, CT-09, CT-11 y CT-14 requieren operaciones de fases posteriores. [Aceptación por RF, prueba, resultado y estado](../traceability/aceptacion-f10.md).

El SRS adjunto se comprobó por revisión, número de páginas y SHA-256. Los criterios académicos se citan según el inventario de fuentes y el manual de continuidad. La copia original de la pauta no estuvo disponible en esta revisión. [Inventario de fuentes](../requirements/source-inventory.md).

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

En `version_work.feature`, F1 y F2 abren la misma revisión, F1 guarda y luego F2 intenta escribir desde la revisión anterior. El paso de Pytest-BDD envía el `PUT` real autenticado; el último paso consulta PostgreSQL para verificar `r1` y `r2`, y que el resumen de F1 permanece. La versión concurrente de esta prueba usa dos conexiones y comprueba un guardado y un 409.

La suite registró **29 escenarios aprobados**, de los cuales 28 son de negocio. Véanse [Gherkin y glue](../../evidence/bdd/recovery.md), [TDD de identidad](../../evidence/tdd/f01-identity.md), [F02/F03](../../evidence/tdd/f02-f03-records.md) y [TDD consolidado](../../evidence/tdd/recovery-integration.md).

**Ciclo F10, avances de tarea.** Dos sesiones del mismo responsable enviaban simultáneamente una nota identificada como la misma operación. El RED encontró dos eventos. El GREEN conserva uno y devuelve estados 201 y 200. La prueba de interfaz simula una respuesta perdida y comprueba que se conserva la clave hasta confirmar. El caso crítico puede ejecutarse en unos segundos sobre la base aislada. [Pruebas, comandos y resultados](../../evidence/tdd/release-hardening.md).

**Ciclo F10, altas y aprobaciones.** La regresión obtuvo 200 al cambiar datos del comando repetido, aunque el registro persistido conservaba los anteriores. La corrección verifica sensibilidad y período contra la decisión de aprobación, y compara el alta con su período original incluso después de agregar otro. Las repeticiones equivalentes continúan recuperando el resultado. En la revisión histórica del frontend, `9b49c3a` simplificó el grupo de acciones después de su ciclo de pruebas. [Historia consolidada](../../evidence/tdd/recovery-integration.md).

## 4. Pruebas unitarias y cobertura

| Componente | Unitarias antes → F10 | Líneas antes → F10 | Ramas antes → F10 |
|---|---:|---:|---:|
| Python | 125 → 139 | 73,77 → 82,63 % | 54,12 → 75,00 % |
| React/TypeScript | 36 → 40 | 86,01 → 91,72 % | 74,36 → 78,07 % |

![Comparación de cobertura unitaria antes y después de F10](cobertura-avance-02.svg)

```sh
uv run --project backend --locked pytest backend/tests/unit --cov=backend/app --cov-config=backend/pyproject.toml --cov-branch --cov-report=xml:backend/coverage.xml
npm --prefix frontend run coverage
```

Los dos componentes superan el 70 % en líneas y ramas según unidades de medida separadas. Backend cumple la primera meta de 80 % de líneas y 70 % de ramas. Frontend supera la meta interna de líneas y queda en 78,07 % de ramas frente al objetivo del 80 %. Los repositorios e invariantes transaccionales tienen evidencia propia en PostgreSQL. [Cobertura por módulo, archivo y ramas faltantes](../../evidence/coverage/release-hardening.md).

| Módulo seleccionado | Cobertura de líneas | Cobertura de ramas |
|---|---:|---:|
| Backend: identidad | 77,97 % | 75,00 % |
| Backend: registros | 86,76 % | 84,09 % |
| Backend: tareas | 78,06 % | 74,29 % |
| Backend: trazabilidad | 60,78 % | 26,19 % |
| Frontend: registros | 97,57 % | 81,63 % |
| Frontend: trazabilidad | 87,50 % | 70,83 % |

## 5. Pruebas de integración

**70 pruebas de integración** y **29 BDD** con PostgreSQL 17.12 aislado. Con las unitarias se comprobaron **238 pruebas backend** y **40 frontend**, 278 en conjunto. La guarda SQL de `0008_immutable_revisions` rechaza modificación y borrado de revisiones previas. El head único `0009_task_progress_key` conserva la auditoría histórica y protege la identidad de los avances.

```sh
cd backend
uv run --locked alembic heads
uv run --locked pytest tests/integration -q -rs
uv run --locked pytest tests/bdd -q -rs
```

CP-02-04 parte de un guardado autorizado y comprueba suspensión, rechazo tras desactivar y conservación de la autoría. La expiración durante un bloqueo produce rollback de datos y auditoría. El historial pierde visibilidad al terminar la asignación o cambiar la sensibilidad usada en la preparación de la prueba. [Evidencia de integración F10](../../evidence/integration/release-hardening.md).

En una base sintética distinta, el recorrido con Edge incluyó bootstrap, inicio de sesión de Dirección, alta de Funcionario y Pregrado, sesiones CDH, solicitud y aprobación, alta de período, asignación, edición, avance, reporte de término, aprobación del cierre, historial y logout. Fue una demostración dirigida de aplicación real. La regresión automatizada de negocio se mantiene en integración y BDD.

## 6. Resultados SonarQube

El análisis de `ddc7977` importó Cobertura XML de Python y LCOV de TypeScript. Se reconstruyó la línea base F00 desde `afd9cea` en una instancia aislada y se conservó la definición `SPECIFIC_ANALYSIS` y los umbrales del Quality Gate. [Detalle de la reconstrucción y exportaciones JSON](../../evidence/sonarqube/final/README.md).

| Métrica | Resultado |
|---|---|
| Calidad del código nuevo | 82,5 % de cobertura y 0,30935 % de duplicación |
| Global | 82,4 % de cobertura, 0,6 % de duplicación |
| Hallazgos abiertos | 0 bugs, 0 vulnerabilidades, 0 Code Smells, 0 Blocker/Critical |
| Ratings y deuda | A en fiabilidad, seguridad y mantenibilidad; deuda 0 min según Sonar |
| Quality Gate | Aprobado, con 82,5 % de cobertura nueva frente al umbral configurado de 80 %. |

El checkpoint anterior tenía 73,5 % de cobertura nueva y 73,6 % de cobertura global con el mismo SHA base del código. En aquella integración se habían corregido cinco Blocker de aserciones de interfaz y un Major en una política de sensibilidad. El candidato reproduce el cero de hallazgos abiertos y supera el umbral vigente. [Historial de análisis](../../evidence/sonarqube/avance-02.md).

## 7. Deuda técnica y siguientes acciones

| Estado | Evidencia y acción |
|---|---|
| Resuelta | Avances duplicados y reintentos que aceptaban cambios silenciosamente. Se conservan pruebas de recuperación, concurrencia y persistencia. |
| Aceptada | TestClient emite una advertencia de compatibilidad con HTTPX y ESLint 9 está fuera de soporte. Se mantuvieron los lockfiles y se verificaron las suites. |
| Aceptada | Cobertura de ramas de interfaz menor al 80 % interno. El mapa unitario muestra las ramas pendientes, principalmente en asignación e identidad. |
| Diferida | Certificación, reclasificación, comentarios y estadísticas. Los CT que dependen de esos flujos se retoman en el alcance autorizado. |
| Pendiente de entrega | Confirmar sección académica y grabar el video de hasta cinco minutos. |

## 8. Conclusiones

Los diez casos acreditados representan el 41,67 % del total de 24. El ciclo de certificación queda pendiente para CU-16 y para los CT que lo requieren. Las regresiones F10 identificaron los efectos repetidos antes de modificar el producto y verificaron el resultado persistido después de corregirlo. Las cifras de cobertura muestran el efecto de comprobar decisiones de identidad, alcance, asignación y conflicto con sus datos y estados reales de aplicación.

## 9. Referencias y anexos

- PSMR-SRS rev. 1.2, 25/09/2026, pp. 10–19, anexos A–D; fuente local privada.
- Rúbrica oficial Avance 02, secciones ii–iv; fuente local privada. [Inventario de fuentes](../requirements/source-inventory.md).
- [Rama de entrega `team/release-hardening`](https://github.com/DaniAuditore/MinRepo/tree/team/release-hardening) · [revisión de código verificada](https://github.com/DaniAuditore/MinRepo/commit/ddc7977e908811eaf27bbd05095ce2d4040f67ff) · [CI de la rama](https://github.com/DaniAuditore/MinRepo/actions?query=branch%3Ateam%2Frelease-hardening) · [instrucciones](../../README.md).
- [Guion de video](avance-02-video.md). Grabar la ejecución local y enlazar el video antes de enviar.
