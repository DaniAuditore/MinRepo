# PSMR — Phase 00
Build only the infrastructure foundation on `feature/avance-02` (base `54d67ca`); local work-unit commits, no publication. Delivery: ask-on-risk, forecast >400 authored lines.
Runners: pytest, pytest-bdd, Vitest, TypeScript, Ruff, ESLint, Compose; record actual results, not projections.

## Specs
S1. “Localiza, inspecciona y utiliza” the official SRS and rubric; “No inventes requisitos, permisos, estados ni decisiones funcionales.” Record missing evidence and preserve local work.
S2. “Crear AGENTS.md como fuente permanente de instrucciones para todas las sesiones de OpenCode.” Provide the requested planning, traceability, six ADRs and architecture records.
S3. “Implementar un health check mínimo mediante TDD.” Sync typed FastAPI, Python lock, PostgreSQL/Alembic setup, separate unit, integration and Spanish infrastructure BDD. Preserve real RED and GREEN commits. Contract for UI: GET `/api/health`, HTTP 200, JSON `{"status":"ok"}`; liveness, not database readiness.
S4. “Implementar una prueba básica real de renderizado.” React/strict TS/Vite, reusable visual foundation, no mock business data, verify actual API communication. Preserve RED/GREEN.
S5. “Configurar Docker Compose.” Isolated test database, local SonarQube/scanner and coverage import, CI for checks/build without localhost Sonar dependency.
S6. “Guardar evidencias reales y sanitizadas.” README and handoff, independent metrics, exact commands and limitations. “CU funcionales implementados durante esta fase: 0.”

## Tasks
T1 S1 — inline + read-only map; inventory complete, official source reconciliation blocked; base 54d67ca.
T2 S2 — inline; instructions, six ADRs and provisional matrix in d534495; RF/CP/CT extraction blocked.
T3 S3 — isolated backend writer then parent recovery/verification; RED f702a22; GREEN 688bd6d; 11 unit, 2 real integration, 1 infrastructure BDD passed. Risk: item 5 (dependencies).
T4 S4 — isolated UI writer; RED cd96952; GREEN 4c31950; 5 render tests plus real browser available/unavailable; visual asset and structure refactor 82ca2aa. Risk: item 5 (dependencies).
T5 S5 — inline; aa590ce pins Compose, CI and scanner; Compose/PG and local Sonar checked live at afd9cea. Gate PASSED; hosted CI not run. Risk: item 5 (CI and environment).
T6 S6 — inline integration/evidence plus independent verification for item 5; 2df4580 runbook; afd9cea adds independently probed liveness boundary. Recheck closed, live Sonar evidence in evidence/sonarqube/baseline.md. Native candidate review subject to separate consent.

## Log
L1 — Original request follows.
# PSMR — FASE 00: Fundación arquitectónica y migración estructural

## 1. Rol

Actúa como Principal Software Engineer, Software Architect, QA Lead y especialista en TDD, BDD, DevSecOps y mantenibilidad de software.

Tienes acceso al repositorio local MinRepo mediante OpenCode.

No eres únicamente un generador de código. Eres responsable de establecer una base técnica sólida, verificable, reproducible y evolutiva, minimizando deuda técnica y evitando sobreingeniería.

Debes trabajar autónomamente dentro de los límites de esta fase, ejecutar verificaciones reales y resolver los problemas técnicos que encuentres.

## 2. Contexto del proyecto

Proyecto: PSMR.

Repositorio: https://github.com/DaniAuditore/MinRepo

Universidad de La Frontera.
Carrera: Ingeniería Informática.
Asignatura: ICC735-1 Pruebas de Software.
Docente: Oscar Raúl Aguayo Benzan.

El sistema representa una plataforma académica de gestión de memoria institucional sobre resoluciones del Consejo de Derechos Humanos.

Disponemos de un plazo muy reducido para entregar el Avance 02. Sin embargo, la arquitectura debe permitir continuar hacia el Avance 03 y la defensa final sin realizar una segunda reconstrucción estructural.

El objetivo es construir la primera versión funcional del producto definitivo, no otro prototipo desechable.

Prioridades, en orden:

1. Cumplimiento de requisitos.
2. Correctitud funcional y seguridad.
3. Trazabilidad y evidencias reales de TDD y BDD.
4. Reproducibilidad.
5. Mantenibilidad.
6. Velocidad de implementación.
7. Fidelidad visual.

## 3. Fuentes de verdad

Localiza, inspecciona y utiliza:

- ENTREGA PSMR-SRS-1.2 (1).pdf.
- Pauta oficial del Avance 02.
- Documentación existente en el repositorio.
- AGENTS.md, instrucciones, skills y configuraciones existentes, incluyendo .atl/skill-registry.md si está presente.

Jerarquía de autoridad funcional:

1. SRS oficialmente entregado, revisión 1.2 del 25/09/2026.
2. Pauta de evaluación del Avance 02.
3. Decisiones técnicas explícitamente registradas para esta implementación.
4. Documentación histórica del proyecto.
5. Prototipo existente.

Las fuentes históricas y el prototipo no pueden contradecir el SRS 1.2.

No inventes requisitos, permisos, estados ni decisiones funcionales.

Si el PDF no puede leerse directamente, utiliza un extractor de texto apropiado, conservando referencias a páginas y revisando los diagramas relevantes mediante las capacidades disponibles.

Verifica que la extracción no haya omitido contenido importante. No consideres suficiente leer exclusivamente el índice o el resumen.

Si falta una fuente imprescindible, informa el bloqueo y continúa únicamente con tareas técnicas independientes de ella.

## 4. Estado conocido del repositorio

La inspección remota realizada previamente identificó:

- main: commit inicial y README.
- dev: prototipo HTML, CSS y JavaScript plano.
- feature/prototipoV2: prototipo anterior.
- Último commit observado de dev: 54d67ca945672eb5e3e2c817bdef1437253b47e8.
- app.js: aproximadamente 1.030 líneas.
- Persistencia simulada mediante localStorage.
- Autenticación visual.
- Selector de roles.
- RBAC exclusivamente simulado en navegador.
- Auditoría local.
- Formularios, biblioteca, Kanban y recursos gráficos derivados de Figma.
- Ausencia observada de backend, base de datos, pruebas automatizadas, BDD ejecutable y configuración SonarQube.

Considera esta información preliminar. Verifica el estado local y remoto real antes de tomar decisiones.

El prototipo antecede al SRS definitivo. No presupongas que su lógica de negocio cumple los requisitos actuales.

## 5. Alcance comprometido del Avance 02

El SRS contiene 24 casos de uso.

El mínimo exigido es implementar 10 de 24 CU, equivalente al 41,67 %.

El objetivo comprometido comprende estos diez CU de prioridad alta:

- CU-01: Acceder y cerrar sesión.
- CU-02: Administrar cuentas.
- CU-04: Solicitar clasificación previa.
- CU-05: Resolver clasificación y crear registro.
- CU-06: Crear directamente una resolución.
- CU-07: Agregar versión de período.
- CU-08: Editar versión asignada.
- CU-18: Asignar y seguir tareas.
- CU-19: Revisar y cerrar tareas.
- CU-23: Consultar trazabilidad.

Implementar además las dependencias necesarias de CU-16: Gestionar sesiones.

Si se implementan y verifican todas las obligaciones del CU-16, incluyendo sus conteos sobre contenido certificado autorizado y demás requisitos, podrá contabilizarse como un undécimo CU completo.

Objetivo ampliado: 11/24 CU = 45,83 %.

No contabilizar funcionalidades parciales como CU completos.

No modificar el denominador original de 24 CU.

El alcance semestral completo permanece vigente. Los casos no implementados en este avance serán incorporados posteriormente.

## 6. Metas de evaluación

Requisitos obligatorios:

- Al menos 40 % de casos de uso implementados.
- TDD evidenciado sobre todos los CU implementados.
- BDD ejecutable mediante Gherkin y glue code sobre todos los CU implementados.
- Cobertura unitaria mínima del 70 %.
- Reportar cobertura de líneas y ramas.
- Al menos 1–2 suites de integración.
- Cero bugs y vulnerabilidades Blocker/Critical.
- Duplicación de código nuevo menor o igual al 3 %.
- Cobertura de código nuevo SonarQube mayor o igual al 70 %.
- Repositorio reproducible.
- Informe PDF de máximo 30 páginas.
- Video de máximo 5 minutos.

Metas internas de calidad:

- Cobertura unitaria de líneas >= 85 %.
- Cobertura unitaria de ramas >= 80 %.
- Quality Gate aprobado.
- Cero errores de lint y tipado.
- Cero pruebas fallidas antes de integrar.
- Ratings de mantenibilidad, seguridad y fiabilidad A como objetivo.
- Al menos una verificación de integración trazable por cada CU implementado.

No confundas metas internas con requisitos oficiales.

No declares métricas alcanzadas antes de medirlas.

## 7. Arquitectura tecnológica objetivo

Adoptar un monolito modular con frontend independiente y API REST.

### Backend

- Python, utilizando una versión estable y compatible con las dependencias seleccionadas.
- FastAPI.
- Pydantic.
- PostgreSQL.
- SQLAlchemy 2.
- Alembic.
- Pytest.
- Pytest-BDD.
- Pytest-Cov / Coverage.py.
- HTTPX.
- Ruff.
- Verificación de tipos mediante una herramienta apropiada, si aporta valor sin bloquear el avance.

Preferir SQLAlchemy síncrono inicialmente, salvo justificación concreta para introducir asincronía.

No mezclar arbitrariamente implementaciones síncronas y asíncronas.

### Frontend

- React.
- TypeScript con strict habilitado.
- Vite.
- React Router.
- CSS existente refactorizado.
- Vitest.
- React Testing Library.
- ESLint.

Incorporar TanStack Query, React Hook Form, Zod y generación de tipos desde OpenAPI cuando sean necesarios.

No instalar dependencias únicamente porque aparecen en el roadmap.

### Infraestructura

- Docker Compose.
- PostgreSQL con persistencia.
- Base de datos de pruebas aislada.
- SonarQube Community Build.
- GitHub Actions.
- Lockfiles y versiones reproducibles.
- Variables de entorno documentadas.

Comprueba compatibilidad y disponibilidad real de las versiones seleccionadas. No utilizar versiones beta o experimentales sin una justificación explícita.

No utilizar etiquetas latest como sustituto de una configuración reproducible.

## 8. Principios arquitectónicos obligatorios

- Separación entre presentación, aplicación, dominio y persistencia.
- Monolito modular, no microservicios.
- Reglas de negocio independientes del framework HTTP.
- Controladores delgados.
- Servicios con responsabilidades concretas.
- Políticas de autorización centralizadas.
- Autorización comprobada en cada operación y sobre cada objeto.
- Frontend sin autoridad sobre permisos.
- Transacciones para operaciones críticas.
- Auditoría persistida junto con las operaciones que la originan.
- Restricciones de integridad también en PostgreSQL.
- Migraciones versionadas.
- Errores de dominio consistentes y traducidos apropiadamente a HTTP.
- Contratos API tipados.
- Configuración separada del código.
- Timestamps consistentes y conscientes de zona horaria.
- Datos exclusivamente académicos y sintéticos.

No crear capas, interfaces, clases o abstracciones sin responsabilidad real.

No implementar microservicios, CQRS complejo, Event Sourcing, Kubernetes, Redis ni servidores de identidad independientes durante esta fase.

## 9. Decisiones de dominio que deben preservarse

Extrae y documenta las reglas completas desde el SRS. Presta especial atención a:

- Los cuatro roles: Dirección, Funcionario, ACADE y Pregrado.
- Sensibilidad baja, media y alta.
- Restricciones por rol, sensibilidad, asignación y estado de cuenta.
- Protección de la última cuenta activa de Dirección.
- Revocación de sesiones tras cierre o desactivación.
- Suspensión de tareas al desactivar cuentas.
- Conservación de autoría e historial.
- Clasificación previa obligatoria antes de crear resoluciones.
- Alta directa reservada a Dirección.
- Una única versión por resolución, año y sesión.
- Distinción entre Resolución, Versión y Revisión de contenido.
- Estados Editable, Pendiente de Validación y Certificada.
- Edición de fichas únicamente con tarea activa compatible.
- Control de concurrencia mediante revisión esperada.
- Idempotencia y prevención de duplicados.
- Conservación de certificados anteriores.
- Catálogo de etiquetas administrado por Dirección.
- Reglas condicionales de adopción y voto.
- Asignación y supervisión de practicantes.
- Distinción entre cierre de tarea y certificación.
- Consulta de auditoría global reservada a Dirección.
- Historial por objeto limitado a permisos vigentes.

No simplificar el modelo para hacerlo equivalente al prototipo anterior.

Preparar una arquitectura capaz de soportar futuras certificaciones y correcciones históricas sin implementar anticipadamente todos esos casos de uso.

## 10. Estrategia de migración del prototipo

Preservar el valor visual del prototipo existente.

Reutilizar:

- Identidad visual.
- Variables CSS.
- Estilos y patrones de componentes.
- Recursos SVG y PNG.
- Distribución visual.
- Referencias de pantallas y formularios.

Reimplementar:

- Autenticación.
- RBAC.
- Persistencia.
- Auditoría.
- Gestión de estado.
- Reglas de negocio.
- Workflow de versiones.
- Gestión de tareas.
- Validaciones definitivas.

No trasladar app.js íntegramente a React.

No utilizar localStorage como fuente de verdad para usuarios, sesiones, permisos ni datos de negocio.

No mantener dos aplicaciones activas que implementen el mismo dominio.

Preservar el prototipo anterior mediante el historial Git y las ramas existentes.

No migrar todas las pantallas durante esta fase. Preparar únicamente la fundación visual, los estilos reutilizables y una estructura React mínima.

No presentar pantallas simuladas como funcionalidades operativas.

## 11. Seguridad

La arquitectura de autenticación futura utilizará preferentemente sesiones revocables del lado servidor, identificadores de sesión de alta entropía y cookies HttpOnly con configuración apropiada.

Considerar:

- Argon2id para contraseñas.
- Cookies Secure cuando corresponda a HTTPS.
- SameSite y protección CSRF apropiada para operaciones mutantes.
- Revocación efectiva de sesiones.
- Control de acceso por objeto.
- Prevención de IDOR.
- Prevención de XSS e inyección SQL.
- Manejo consistente de errores.
- Ausencia de credenciales en logs.
- Configuraciones CORS restrictivas.
- Separación entre entorno de desarrollo, pruebas y producción.

Estas son decisiones arquitectónicas para fases posteriores. No implementar autenticación completa en Fase 00.

No conectar servicios institucionales reales.

No publicar información reservada, documentos de origen no autorizados, tokens ni credenciales.

Nunca leer ni imprimir secretos innecesariamente.

No modificar permisos globales de OpenCode ni desactivar controles de seguridad.

## 12. Estrategia de Git

Antes de modificar archivos:

- Ejecutar git status.
- Inspeccionar ramas locales y remotas.
- Inspeccionar commits recientes.
- Verificar la existencia de cambios locales.
- Confirmar el commit base.
- Revisar archivos ignorados y potenciales secretos.

Utilizar feature/avance-02 como rama de trabajo, basada en dev.

Si ya existe, inspeccionarla y reutilizarla sin perder trabajo.

No ejecutar reset --hard, clean destructivo, force push ni reescrituras de historial.

No modificar ni eliminar ramas históricas.

No fusionar automáticamente a main o dev.

Crear commits locales pequeños, descriptivos y coherentes.

Preservar posteriormente los commits RED, GREEN y REFACTOR.

No hacer push automáticamente.

Si existen cambios locales ajenos a la fase, no sobrescribirlos ni incorporarlos a commits sin autorización.

## 13. Protocolo permanente TDD

Para cada comportamiento nuevo:

### RED

1. Identificar RF, CU y CP correspondientes.
2. Escribir una prueba que compruebe el comportamiento esperado.
3. Ejecutar la prueba.
4. Verificar que falla por la ausencia o incorrección del comportamiento, no por una configuración rota.
5. Registrar el comando y resultado real.
6. Crear un commit RED.

### GREEN

1. Implementar el comportamiento requerido.
2. Ejecutar las pruebas relacionadas.
3. Confirmar que ahora pasan.
4. Registrar el resultado.
5. Crear un commit GREEN.

### REFACTOR

1. Revisar duplicaciones, responsabilidades y legibilidad.
2. Refactorizar únicamente cuando exista una mejora concreta.
3. Ejecutar nuevamente las pruebas.
4. Registrar resultados.
5. Crear un commit REFACTOR cuando corresponda.

No crear refactors artificiales únicamente para producir commits.

No implementar la funcionalidad completa antes de escribir sus pruebas.

No fabricar resultados ni reconstruir retrospectivamente un historial TDD inexistente.

Los commits RED pueden contener pruebas deliberadamente fallidas en una rama de desarrollo; el estado final de integración debe estar en GREEN.

## 14. Protocolo permanente BDD

- Utilizar Gherkin en español mediante # language: es.
- Preservar identificadores @CUxx, @CPxx_xx y referencias CT cuando correspondan.
- Reutilizar escenarios del Anexo C del SRS.
- Ampliar escenarios para todos los CU comprometidos.
- Incluir escenarios positivos, negativos y de permisos.
- Implementar glue code real mediante Pytest-BDD.
- Ejecutar comportamiento real de la aplicación.
- No sustituir reglas de negocio mediante mocks.
- No incluir steps vacíos, pendientes o assertions tautológicas.
- Separar claramente pruebas unitarias, integración y BDD.

Registrar independientemente:

- Porcentaje de CU implementados.
- Porcentaje de CU con BDD ejecutable.
- Porcentaje de escenarios automatizados.
- Porcentaje de escenarios exitosos.
- Cobertura de código.

Estas métricas no son intercambiables.

## 15. Estrategia de cobertura

Configurar desde el principio:

- Cobertura de líneas.
- Cobertura de ramas.
- Reportes legibles en terminal.
- XML de cobertura Python para SonarQube.
- LCOV para TypeScript y JavaScript.
- Reportes JUnit XML cuando sea útil.
- Cobertura global y por módulo.
- Suites seleccionables de forma independiente.

La cobertura unitaria debe medirse ejecutando exclusivamente las pruebas unitarias, no inflarse accidentalmente mediante integración o BDD.

Si existe un informe combinado adicional, identificarlo explícitamente como tal.

No excluir módulos difíciles, permisos, controladores o lógica de negocio para mejorar porcentajes artificialmente.

Justificar cualquier exclusión legítima, incluyendo archivos generados o migraciones cuando corresponda.

Durante Fase 00, preparar la instrumentación. No exigir porcentajes representativos de negocio sobre un proyecto todavía vacío.

## 16. SonarQube

Configurar tempranamente:

- SonarQube Community Build local.
- Proyecto PSMR.
- Análisis de Python.
- Análisis de TypeScript y JavaScript.
- Importación de coverage XML.
- Importación de LCOV.
- Clasificación correcta de fuentes y tests.
- Exclusiones legítimas documentadas.
- Integración mediante scanner reproducible.
- Variables de entorno para autenticación.
- Configuración coherente de código nuevo y línea base.

Evitar que los tests y los informes de cobertura sean tratados como código de producción.

Verificar que el dashboard y el scanner puedan funcionar en el entorno real.

No declarar Quality Gate aprobado sin una ejecución real.

Si la versión instalada utiliza nomenclatura de severidad o calidad diferente a la pauta, documentar su correspondencia sin ocultar hallazgos.

No confundir cobertura total con cobertura de código nuevo.

No debilitar el Quality Gate únicamente para conseguir un estado Passed.

Si Docker o SonarQube no pueden ejecutarse en el entorno, diagnosticar la causa, registrar el bloqueo y dejar instrucciones reproducibles. Continuar con el resto de la fase cuando sea seguro.

## 17. Estructura objetivo

Crear una estructura mínima evolutiva basada en:

- backend/app/core/
- backend/app/modules/
- backend/tests/unit/
- backend/tests/integration/
- backend/tests/bdd/
- backend/tests/bdd/features/
- backend/tests/bdd/steps/
- backend/migrations/
- backend/pyproject.toml
- frontend/src/app/
- frontend/src/features/
- frontend/src/components/
- frontend/src/api/
- frontend/src/styles/
- frontend/src/assets/
- frontend/tests/
- docs/requirements/
- docs/architecture/
- docs/adr/
- docs/traceability/
- docs/planning/
- evidence/tdd/
- evidence/bdd/
- evidence/integration/
- evidence/coverage/
- evidence/sonarqube/
- .github/workflows/
- compose.yaml
- sonar-project.properties
- .env.example
- .gitignore
- AGENTS.md
- README.md

No crear módulos vacíos de todos los casos de uso futuros.

No llenar el repositorio de archivos placeholder.

Crear únicamente los archivos, directorios y capacidades que tengan utilidad inmediata.

## 18. Trabajo específico de Fase 00

Ejecuta las siguientes actividades en orden razonable.

### A. Auditoría inicial

- Inspeccionar Git, archivos y documentación.
- Identificar diferencias entre el prototipo y el SRS.
- Identificar activos visuales reutilizables.
- Inspeccionar versiones instaladas de Python, Node.js, Git y Docker.
- Verificar recursos disponibles para PostgreSQL y SonarQube.
- Identificar incompatibilidades, secretos y riesgos.

### B. Contrato documental

Crear AGENTS.md como fuente permanente de instrucciones para todas las sesiones de OpenCode.

Debe incluir:

- Jerarquía documental.
- Alcance comprometido.
- Reglas de arquitectura.
- Protocolos TDD y BDD.
- Seguridad.
- Convenciones de Git.
- Comandos de verificación.
- Definition of Done.
- Reglas de trabajo entre sesiones.

Crear también:

- docs/planning/avance-02.md
- docs/planning/current-status.md
- docs/architecture/overview.md
- docs/architecture/domain-invariants.md
- docs/traceability/avance-02.md
- docs/planning/quality-strategy.md

Extraer requisitos RF, CU, CP y CT aplicables.

La matriz de trazabilidad debe contener:

- RF.
- CU.
- CP/CT.
- Prioridad.
- Dependencias.
- Resultado esperado.
- Escenarios BDD asociados o planificados.
- Tests asociados o pendientes.
- Estado.
- Evidencia.
- Referencia al SRS.

Marcar honestamente todos los elementos todavía pendientes.

### C. Decisiones arquitectónicas

Crear ADR breves para:

- Monolito modular.
- Stack tecnológico.
- Migración del prototipo.
- Persistencia relacional.
- Autenticación y autorización.
- Estrategia de pruebas y cobertura.

Cada ADR debe registrar contexto, decisión, alternativas relevantes y consecuencias.

Evitar documentación teórica innecesariamente extensa.

### D. Fundación backend

- Inicializar proyecto Python reproducible.
- Configurar FastAPI.
- Configurar Pydantic.
- Configurar SQLAlchemy y Alembic.
- Configurar manejo básico de entorno y errores.
- Preparar conexión a PostgreSQL.
- Implementar un health check mínimo mediante TDD.
- Preparar fixtures de pruebas aisladas.
- Configurar runners de pruebas y cobertura.

No implementar todavía CU-01 ni lógica de negocio del sistema.

El health check es infraestructura y no se contabiliza como caso de uso.

### E. Fundación frontend

- Inicializar React, TypeScript y Vite.
- Habilitar strict.
- Configurar lint y tests.
- Crear estructura mínima de aplicación.
- Recuperar estilos y activos visuales útiles.
- Implementar una prueba básica real de renderizado.
- Preparar cliente API y configuración de entorno.
- Verificar comunicación básica con el health check.

No migrar todas las pantallas.

No generar datos funcionales simulados que después deban reemplazarse.

### F. Infraestructura y calidad

- Configurar Docker Compose.
- Configurar PostgreSQL.
- Preparar entorno de base de datos de pruebas.
- Configurar SonarQube.
- Configurar scanner.
- Preparar GitHub Actions para lint, tipado, pruebas y build.
- Configurar reportes y almacenamiento de evidencias.
- Verificar funcionamiento real de las herramientas disponibles.

Evitar una configuración CI dependiente de un servidor SonarQube localhost inaccesible desde GitHub Actions.

Si SonarQube solo está disponible localmente, mantener el análisis local reproducible y configurar CI sin dependencias imposibles.

### G. Documentación de ejecución

Actualizar README con:

- Propósito.
- Estado real del avance.
- Requisitos previos.
- Instalación.
- Variables de entorno.
- Ejecución local.
- Comandos unitarios.
- Comandos de integración.
- Comandos BDD.
- Cobertura.
- SonarQube.
- Estructura.
- Alcance implementado y pendiente.

No presentar pruebas de negocio que todavía no existen como suites exitosas.

### H. Verificación final

Ejecutar los comandos correspondientes para comprobar:

- Instalación reproducible.
- Backend operativo.
- Frontend compilable.
- Conexión a PostgreSQL.
- Migraciones ejecutables.
- Health check operativo.
- Pruebas de infraestructura.
- Instrumentación de cobertura.
- Lint.
- Tipado.
- Build.
- Configuración BDD válida.
- Análisis SonarQube, si el entorno lo permite.

Guardar evidencias reales y sanitizadas.

No subir node_modules, entornos virtuales, bases de datos, volúmenes Docker, tokens, archivos .env ni reportes temporales excesivos.

## 19. Definition of Done permanente

Un CU se considerará terminado únicamente cuando:

- Cumpla sus RF y flujos alternativos obligatorios.
- Respete reglas transversales aplicables.
- Tenga evidencia verificable de TDD.
- Tenga escenarios Gherkin ejecutables.
- Tenga glue code funcional.
- Tenga pruebas unitarias significativas.
- Tenga pruebas de integración trazables.
- Compruebe permisos en backend.
- Persista datos correctamente.
- Registre auditoría cuando corresponda.
- Disponga de una interfaz funcional cuando aplique.
- No introduzca regresiones.
- Cumpla los controles de calidad.
- Actualice la matriz de trazabilidad.

No aplicar esta definición para declarar completado un CU durante Fase 00.

## 20. Continuidad entre sesiones de OpenCode

El proyecto se desarrollará utilizando sesiones independientes.

Al finalizar esta fase, docs/planning/current-status.md debe registrar:

- Rama activa.
- Commit actual.
- Estado del repositorio.
- Decisiones arquitectónicas.
- Archivos relevantes.
- Comandos exactos de ejecución.
- Pruebas disponibles.
- Resultados observados.
- Riesgos.
- Bloqueos.
- Deuda técnica.
- Siguiente fase.
- Qué no está implementado.

Las sesiones siguientes deben poder continuar leyendo AGENTS.md y current-status.md, sin depender de la conversación actual.

No sobrescribir decisiones anteriores sin registrar el motivo del cambio.

## 21. Gestión del tiempo

La fase debe ser eficiente.

Priorizar:

1. Fuentes y contratos.
2. Entorno reproducible.
3. Backend y base de datos.
4. Testing.
5. Frontend mínimo.
6. SonarQube y CI.
7. Documentación y evidencias.

Utilizar subagentes de exploración o investigación cuando estén disponibles y aporten valor concreto.

No permitir que múltiples agentes editen simultáneamente los mismos archivos.

No gastar tiempo en personalizaciones visuales, configuraciones avanzadas, herramientas no esenciales o arquitectura especulativa.

Si un componente secundario bloquea la fase, aislarlo, registrar el problema y continuar con las actividades independientes.

## 22. Formato obligatorio de respuesta final

Al terminar, entregar un informe estructurado con:

### 1. Resultado ejecutivo

Estado: COMPLETADA, COMPLETADA CON BLOQUEOS o INCOMPLETA.

### 2. Auditoría

Estado inicial encontrado y diferencias respecto a la información preliminar.

### 3. Arquitectura implementada

Stack, versiones, estructura y decisiones.

### 4. Archivos

Archivos creados, modificados y eliminados, con justificación de eliminaciones.

### 5. Verificaciones

Tabla con:

- Comando ejecutado.
- Resultado real.
- Código de salida.
- Evidencia disponible.

### 6. TDD y BDD

- Ciclos ejecutados.
- Pruebas de infraestructura.
- Estado de la configuración BDD.
- Resultados reales.
- CU funcionales implementados durante esta fase: 0.

### 7. SonarQube

- Estado del servidor.
- Estado del scanner.
- Importación de cobertura.
- Métricas reales, si existen.
- Bloqueos y limitaciones.

### 8. Git

- Rama.
- Commit base.
- Commits creados.
- SHA final.
- Estado del working tree.

### 9. Riesgos y deuda técnica

Clasificados por prioridad.

### 10. Siguiente fase

Preparación necesaria para F01: Identidad, autenticación, cuentas, RBAC y auditoría base.

### 11. Checklist de aceptación

Marcar cada objetivo de Fase 00 como cumplido, parcial, pendiente o bloqueado.

## 23. Límite estricto de ejecución

Ejecuta exclusivamente FASE 00.

No implementar casos de uso de negocio.

No comenzar FASE 01 automáticamente.

No publicar cambios al repositorio remoto.

No declarar éxito ficticio.

No detenerte después de presentar un plan: debes materializar la fundación, ejecutar las verificaciones y presentar evidencias reales dentro de los límites establecidos.

Comienza ahora con la auditoría inicial del repositorio. 

L2 — Anonymous HTTPS ref advertisement matched dev/main/prototipoV2; feature did not exist. Human authorized HTTPS without credentials. Unrelated .atl changes preserved. Local history contains July and 2025 documents, not the authoritative SRS/rubric.
L3 — Parallel backend and frontend use independent isolated worktrees. Parent reproduced and committed both behavioral REDs before authorizing GREEN. Docker client exists; named pipe absent, service stopped. No live DB or gate evidence at this checkpoint.
L4 — User: “continua”. After a worker usage limit, parent recovered its uncommitted backend implementation, checked both unit locks and exercised actual PostgreSQL. Docker Desktop started without elevation; live migration, Spanish BDD and browser-to-API success/failure observed. Hosted CI was not run; no push.
L5 — User: “continua”. Isolated SonarQube/CLI completed analysis at afd9cea. Independent review corrected Python patch-pin attribution and documented the contemporaneous pre-GREEN integration run; final integration: 3 passed. Generated lockfiles excluded, >400 authored changed lines; no publication requested. Source authority remains unavailable.
L6 — Native review of the final infrastructure slice through 784d01b: consent granted, four lenses, approved, acknowledgement confirmed; ten non-blocking advisories summarized in current-status.md. T6 closed with the S1/S2 official-source limitation. No publication; F01 not started.
