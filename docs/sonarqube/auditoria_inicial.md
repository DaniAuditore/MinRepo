# Auditoría inicial

La raíz Git es `MinRepo/`. El enunciado y el tutorial están en `contexto/`, junto al repositorio. El checkout quedó limpio antes de iniciar la actividad. `git fetch --no-tags --verbose origin` confirmó las referencias. `origin/main` en `98c071c2ff4030bb8e150baecbad90acbc462377` integra el Avance 02 y contiene a `origin/dev` (`54d67ca945672eb5e3e2c817bdef1437253b47e8`). Se usó `main` como rama de integración para preservar el producto vigente. La rama de trabajo es `feature/sonarqube-quality-analysis`.

| Área | Inventario |
|---|---|
| Producto | PSMR, plataforma académica de memoria institucional para resoluciones del Consejo de Derechos Humanos. Gestiona identidades, sesiones CDH, solicitudes, versiones, tareas y trazabilidad. |
| Backend | Monolito modular Python 3.12 y FastAPI, con capas HTTP, servicios, dominio y persistencia síncrona. SQLAlchemy, psycopg, PostgreSQL 17 y Alembic. |
| Frontend | React 19 y TypeScript, con Vite, cliente HTTP y proxy de desarrollo `/api`. |
| Pruebas | Pytest para unitarias e integración, pytest-bdd para Gherkin en español y Vitest/Testing Library para frontend. La base de pruebas efímera mantiene las pruebas de integración separadas de desarrollo. |
| Herramientas | `uv.lock`, `package-lock.json`, Ruff, ESLint, TypeScript, Coverage.py en Cobertura XML y V8 en LCOV. CI conserva cobertura unitaria separada de integración y BDD. |
| Configuración | `compose.yaml` define PostgreSQL, SonarQube y scanner con digest. `sonar-project.properties` separa fuentes, pruebas y reportes. `AGENTS.md`, ADR-006 y la trazabilidad del Avance 02 fijan las convenciones y las suites. |
| Antecedentes | Las mediciones F00, F11 y F12 son históricas. F12 informó cero hallazgos abiertos en MQR para otra revisión y otro alcance. El foro requiere una medición nueva. |

Comparación en una instancia independiente, con versiones del Compose original y los reportes unitarios usados por el proyecto. El alcance estático del foro incluye `backend/app`, `backend/migrations` y `frontend/src`. Las migraciones versionadas son código que se ejecuta al desplegar y se validan en integración. Su cobertura unitaria se interpreta con esa diferencia de alcance. Las pruebas se clasifican por separado y las dependencias, activos externos, documentación, historial y evidencias quedan fuera de las fuentes por la delimitación inicial.

Se revisó la «Guía Rápida para uso de SonarQube con Docker» de Gabriel Aillapán San Martín. Se adoptaron el contenedor aislado, el dashboard local y la autentificación con token. El ejemplo de Maven se adaptó al scanner CLI, Python y TypeScript. Docker Engine 29.10.1 y Compose 5.8.1 estaban disponibles. Se instalaron Python 3.12.13, Node 24.14.1 y npm 11.11.0 en el espacio de trabajo. Se reutilizaron los lockfiles y el progreso del análisis se consultó en Compute Engine.
