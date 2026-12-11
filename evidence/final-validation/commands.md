# Comandos reproducibles F11

11/12/2026, Windows, revisión `36a965bd440147876713c952db21df925fe08481`. Consulte [demo local](../../docs/delivery/demo-local.md) para iniciar los servicios y cargar la configuración privada. Los tiempos indicados en los resultados miden el comando completo, salvo indicación contraria.

| Desde | Comando | Resultado |
|---|---|---|
| Raíz | `git status --short --branch`; `git fetch origin`; `git branch -a`; `git log --oneline --all -n 35` | Comprobación inicial completada; worktree para preservar `.atl/`. |
| `backend` | `uv sync --locked --python 3.12`; `uv run --locked ruff check .`; `uv run --locked ruff format --check .` | Salida 0; 102 archivos ya formateados. |
| Raíz | `uv run --project backend --locked pytest backend/tests/unit --cov=backend/app --cov-config=backend/pyproject.toml --cov-branch --cov-report=term --cov-report=xml:backend/coverage.xml --junitxml=backend/reports/unit.xml -q -W error::starlette.exceptions.StarletteDeprecationWarning` | Salida 0; 162/0/0. |
| `backend` | `uv run --locked pytest tests/integration -q -rs --junitxml=reports/integration.xml -W error::starlette.exceptions.StarletteDeprecationWarning` | Salida 0; 72/0/0. |
| `backend` | `uv run --locked pytest tests/bdd -q -rs --junitxml=reports/bdd.xml -W error::starlette.exceptions.StarletteDeprecationWarning` | Salida 0; 29/0/0. |
| `backend` | `uv run --locked alembic heads`; `uv run --locked alembic current`; `uv run --locked alembic upgrade head --sql` | Salida 0; head único y esquema demo al día. |
| `frontend` | `npm.cmd ci`; `npm.cmd run lint`; `npm.cmd run typecheck`; `npm.cmd run coverage`; `npm.cmd run build` | Salida 0; 46/0/0. Compilación: Vite 1,11 s en su fase de empaquetado. |
| Raíz | `docker compose --env-file <privado> -f compose.yaml -f <override-privado> -p psmr-f11-4c14e19 --profile test --profile quality config -q` | Salida 0 (sin exponer configuración). |
| Raíz | `curl.exe -fsS http://127.0.0.1:5517/api/health`; `curl.exe -fsS http://127.0.0.1:9000/api/system/status` | API `ok`; Sonar `UP`. |

Los comandos de suite se ejecutaron en secuencia cuando compartían la BD descartable. Los chequeos estáticos y migraciones no tienen conteo de pruebas independiente. No se versionan volcados de errores de preparación ni cobertura combinada.
