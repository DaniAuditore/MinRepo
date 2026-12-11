# Demostración F11 en Windows

Use el worktree `MinRepo-worktrees/final-validation` y los datos **sintéticos** ya preparados. Revisión funcional `36a965b`. Puertos de esta máquina:

| Servicio | Loopback | Proyecto / datos |
|---|---|---|
| PostgreSQL demo | 56431 | `psmr-f11-4c14e19`, volumen persistente |
| PostgreSQL pruebas | 55432 | `psmr-f11-4c14e19`, tmpfs descartable |
| FastAPI / React | 5800 / 5517 | Proxy Vite hacia FastAPI en loopback |
| SonarQube | 9000 | `psmr-f00-10c6c0d`, volúmenes originales preservados |

## Iniciar

Abra Docker Desktop con motor Linux. En PowerShell, desde la raíz:

```powershell
$local = "$env:LOCALAPPDATA\PSMR\f11-4c14e19"
docker compose --env-file "$local\compose.env" -f compose.yaml -f "$local\ports.yaml" -p psmr-f11-4c14e19 --profile test up -d --wait db test-db
docker compose --env-file "$env:LOCALAPPDATA\PSMR\phase00-10c6c0d\compose.env" -p psmr-f00-10c6c0d --profile quality up -d sonar
```

En una segunda terminal PowerShell, desde la raíz, prepare el backend:

```powershell
$local = "$env:LOCALAPPDATA\PSMR\f11-4c14e19"
$config = ConvertFrom-StringData (Get-Content -Raw "$local\compose.env")
$env:DATABASE_URL = $config.DATABASE_URL
$env:PSMR_TRUSTED_ORIGIN = 'http://127.0.0.1:5517'
$env:PSMR_ALLOW_LOOPBACK_HTTP = '1'
Set-Location backend
uv sync --locked --python 3.12
uv run --locked alembic upgrade head
uv run --locked uvicorn app.main:app --host 127.0.0.1 --port 5800
```

En una tercera terminal, desde la raíz:

```powershell
Set-Location frontend
$env:PSMR_API_PORT = '5800'
npm.cmd ci
npm.cmd run dev -- --host 127.0.0.1 --port 5517 --strictPort
```

`http://127.0.0.1:5517` debe mostrar API disponible. `http://127.0.0.1:9000/api/system/status` debe indicar `UP`; abra luego [el dashboard local](http://127.0.0.1:9000/dashboard?id=PSMR). Si inicia de cero en otra máquina, siga [README](../../README.md) con nuevas contraseñas aleatorias y el CLI de bootstrap. La copia de Sonar necesita la línea base F00; no cambie la referencia al código final.

## Recorrido y comandos de grabación

Las cuentas de demostración son `F11-D1` (Dirección), `F11-F1` (Funcionario), `F11-A1` (ACADE) y `F11-P1` (Pregrado). Las credenciales sintéticas están sólo en el archivo privado de ejecución bajo `$local`; no abra el archivo mientras graba. Use una cuenta adicional de ensayo para demostrar desactivación. En **Sesiones**, use las ordinarias 11 y 12 de 2026; en **Resoluciones**, use «Resolución sintética F11». Asigne una nueva tarea a Pregrado con F1 supervisor para reproducir avance y cierre.

Desde la raíz, con dependencias ya instaladas:

```powershell
uv run --project backend --locked pytest backend/tests/unit --cov=backend/app --cov-config=backend/pyproject.toml --cov-branch --cov-report=term
npm.cmd --prefix frontend run coverage
```

En otra terminal, desde la raíz, ejecute integración y BDD en secuencia:

```powershell
$config = ConvertFrom-StringData (Get-Content -Raw "$env:LOCALAPPDATA\PSMR\f11-4c14e19\compose.env")
$env:TEST_DATABASE_URL = $config.TEST_DATABASE_URL
Set-Location backend
uv run --locked pytest tests/integration -q -rs
uv run --locked pytest tests/bdd -q -rs
```

Medición F11 con variantes de reporte: backend unitarias **10,50 s** de comando; Vitest **7,52 s** en el runner; integración **35,53 s**, BDD **16,98 s**. Reserve unos 60 s para las dos últimas suites, más el arranque antes de grabar.

## Recuperar o detener

- Si el daemon no responde, inicie Docker Desktop. Compruebe el puerto ocupado antes de usarlo; la guarda de integración sólo admite 55432. No la desactive.
- Si `npm ci` falla con `EPERM` en `esbuild.exe`, detenga el Vite de esta demo antes de reinstalar.
- Para parar, use Ctrl+C en Vite y Uvicorn. Use los comandos Compose anteriores con `stop db test-db` o `stop sonar sonar-db` en lugar de `up`. No use `down -v`: el volumen demo y la línea base Sonar son necesarios. La BD temporal de pruebas se vuelve a crear al iniciarla.
