# PSMR · Memoria institucional

Plataforma académica de la Universidad de La Frontera para resoluciones del Consejo de Derechos Humanos. [La aceptación local F12](evidence/f12/README.md) acredita **10/24 CU completos (41,67 %) y 43/43 CP de alcance**. CU-08 preserva la certificación previa al editar; CU-16 aporta calendario y tiene pendientes los conteos certificados.

Consulte el [estado verificado](docs/planning/current-status.md), la [matriz de trazabilidad](docs/traceability/avance-02.md) y el [contrato para contribuir](AGENTS.md).

## Ejecutar la aplicación

Requisitos probados: Python 3.12, uv 0.10.9, Node 24.14.1, npm 11.11.0. Para persistencia y análisis: Docker con contenedores Linux y Compose. En Windows, utilice `py -3.12` para identificar el intérprete y `npm.cmd` si PowerShell bloquea `npm.ps1`.

1. Desde la raíz, copie `.env.example` a `.env`. Reemplace las tres contraseñas de ejemplo por valores **distintos, aleatorios y locales**, usando caracteres URL-safe. Actualice también las dos URL. No publique `.env` ni copie sus valores en evidencias.
2. `docker compose --profile test up -d --wait db test-db`. Desarrollo: `127.0.0.1:5432/psmr`, con volumen persistente. Pruebas: `127.0.0.1:55432/psmr_test`, almacenamiento temporal independiente.
3. Exporte `DATABASE_URL` y `TEST_DATABASE_URL` al proceso que ejecuta Python. Compose lee `.env`; Python no lo importa automáticamente. En PowerShell, desde la raíz, para un archivo local creado a partir del ejemplo:

   ```powershell
   $local = ConvertFrom-StringData (Get-Content -Raw .env)
   $env:DATABASE_URL = $local.DATABASE_URL
   $env:TEST_DATABASE_URL = $local.TEST_DATABASE_URL
   ```

4. En una terminal:

   ```sh
   cd backend
   uv sync --locked --python 3.12
   uv run --locked alembic upgrade head
   uv run --locked python -m app.identity.bootstrap
   uv run --locked uvicorn app.main:app --host 127.0.0.1 --port 8000
   ```

5. En otra terminal:

   ```sh
   cd frontend
   npm ci
   npm run dev -- --host 127.0.0.1 --port 5173 --strictPort
   ```

La provisión solicita la contraseña (mínimo 12 caracteres) en una terminal interactiva; ejecútela solo al iniciar una base sin cuentas. Antes de arrancar Uvicorn para desarrollo local, exporte `PSMR_TRUSTED_ORIGIN=http://127.0.0.1:5173` y `PSMR_ALLOW_LOOPBACK_HTTP=1`. Con HTTPS, configure el origen exacto y deje desactivada la excepción de loopback para que la cookie sea Secure.

Abra `http://127.0.0.1:5173`, inicie sesión con la cuenta recién creada y use **Administrar cuentas** para registrar las cuentas de ensayo. `PSMR_API_PORT` configura únicamente el puerto loopback del proxy de desarrollo. `/api/health` indica si la API responde; la consulta no comprueba PostgreSQL.

### Recorrer el avance

1. En **Sesiones**, Dirección o Funcionario registra una sesión CDH.
2. En **Solicitudes**, Funcionario pide clasificación y Dirección resuelve; en **Resoluciones**, Dirección también puede crear un registro directo. Dirección o Funcionario puede agregar un período.
3. En **Tareas**, asigne una versión a una cuenta activa. Cuando Dirección asigna a un practicante, elija al funcionario supervisor. Inicie sesión como responsable y abra la tarea para editar la versión o informar avances. El cierre no certifica la versión.
4. En **Trazabilidad**, consulte el historial de una resolución o período autorizado. Dirección puede además filtrar la auditoría global.

## Verificación

| Directorio | Comando | Qué prueba |
|---|---|---|
| `backend` | `uv run --locked pytest tests/unit` | Comportamiento aislado, sin PostgreSQL |
| `backend` | `uv run --locked alembic heads` y `uv run --locked pytest tests/integration -rs` | Head único y suites con PostgreSQL de prueba vacío; sin `TEST_DATABASE_URL`, se omiten los casos de BD |
| `backend` | `uv run --locked pytest tests/bdd -rs` | Gherkin en español; los escenarios de negocio necesitan `TEST_DATABASE_URL` |
| `backend` | `uv run --locked ruff check .` y `uv run --locked ruff format --check .` | Lint y formato |
| `backend` | `uv run --locked alembic upgrade head --sql` | SQL de la migración, sin sustituir la ejecución real |
| `frontend` | `npm run test -- --run` | Renderizado y estados de red |
| `frontend` | `npm run lint`, `npm run typecheck`, `npm run build` | Análisis estático, tipado estricto y compilación |
| Raíz | `docker compose --env-file .env.example --profile test --profile quality config -q` | Validación de Compose, sin mostrar secretos ni iniciar servicios |

**Cobertura exclusivamente unitaria**, desde la raíz:

```sh
uv run --project backend --locked pytest backend/tests/unit --cov=backend/app --cov-config=backend/pyproject.toml --cov-branch --cov-report=term-missing --cov-report=xml:backend/coverage.xml --junitxml=backend/reports/unit.xml
npm --prefix frontend run coverage
```

Los informes son `backend/coverage.xml` y `frontend/coverage/lcov.info`. Las tablas de terminal separan archivos y ramas. Cero ramas instrumentadas no equivale a demostrar cobertura de decisiones de negocio. CI conserva XML/LCOV como artefactos temporales; no comprueba un SonarQube de `localhost` en un runner remoto.

## SonarQube local

El [informe del Foro 07](docs/sonarqube/README.md) documenta una evaluación independiente del Avance 02, con su propia comparación reproducible y las evidencias de ambos análisis.

[Informe PDF del Foro 07](docs/sonarqube/Informe_SonarQube_MinRepo.pdf) · [Informe Word editable](docs/sonarqube/Informe_SonarQube_MinRepo.docx)

1. Genere ambos informes sobre el código a analizar. Inicie `docker compose --profile quality up -d sonar`; espere a que `http://127.0.0.1:9000/api/system/status` indique `UP`.
2. Para reproducir este avance use la instancia con el análisis F00 y seleccione ese análisis como referencia explícita. Una instalación nueva necesita reproducir primero [la línea base F00](evidence/sonarqube/baseline.md); un análisis inicial del avance por sí solo no mide el código nuevo respecto de F00. No reduzca el Quality Gate.
3. Cree un token de análisis del proyecto e inyéctelo como `SONAR_TOKEN` **solo** en el proceso del scanner. No lo escriba en archivos versionados, argumentos de línea de comandos ni registros. Ejecute:

   ```sh
   docker compose --profile quality run --rm --no-deps scanner
   ```

4. Verifique la importación de ambos informes y distinga métricas globales de código nuevo, hallazgos por severidad y resultado real del gate. Un scanner que no se ejecutó no da un gate aprobado. Para parar servicios use `docker compose --profile test --profile quality stop`; no elimine volúmenes persistentes.

## Estructura y siguiente avance

`backend/app/` contiene la API y su configuración; `backend/migrations/` versiona el esquema. `backend/tests/` separa unitarias, integración y BDD. `frontend/src/` separa interfaz, cliente HTTP y estilos; `frontend/tests/` queda fuera de las fuentes de producción. `docs/` conserva requisitos, arquitectura, decisiones y planificación; `evidence/` contiene resúmenes verificables, no credenciales ni volcados completos.

El alcance del Avance 02 es 10/24 CU completos; CU-16 solo suma si se verifica íntegramente. Las fuentes oficiales se consultan localmente y sus originales quedan fuera del repositorio.

## Entrega académica

- Revisión funcional [`ac51229eb51b9003773e923dc769ea585b880e6a`](https://github.com/DaniAuditore/MinRepo/tree/ac51229eb51b9003773e923dc769ea585b880e6a) en [`team/final-validation`](https://github.com/DaniAuditore/MinRepo/tree/team/final-validation). [CI de la rama](https://github.com/DaniAuditore/MinRepo/actions?query=branch%3Ateam%2Ffinal-validation) · [Estado de entrega](docs/planning/current-status.md).
- [Informe](docs/delivery/avance-02-informe.md), [pauta](docs/delivery/cumplimiento-avance-02.md), [guion](docs/delivery/avance-02-video.md) y [demo Windows](docs/delivery/demo-local.md).
- [Evidencias F12](evidence/f12/README.md) · [SonarQube F12](evidence/sonarqube/f12-local/README.md) · [Antecedente F11](evidence/final-validation/final-summary.md).
