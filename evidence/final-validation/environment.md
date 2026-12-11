# Entorno F11

11/12/2026, checkout `team/final-validation`; base `4c14e199debc470a7294a3d124d47c9530f3559f`, revisión funcional final `36a965bd440147876713c952db21df925fe08481`.

| Área | Observado |
|---|---|
| Windows | Windows 11 Home Single Language 10.0.26200, PowerShell; 29 GiB libres en C: al inicio y ~1,7 GiB de RAM libre al final de la reproducción. |
| Herramientas | Git 2.53.0.windows.2; `py -3.12` 3.12.10, entorno uv CPython 3.12.13; uv 0.10.9; Node 24.14.1; npm 11.11.0; Edge 158.0.4370.61 con Playwright. |
| Contenedores | Docker 29.2.1, Desktop 4.64.0, Compose 5.1.0, motor Linux WSL2 (16 CPU y ~7,7 GiB asignados). La primera consulta al daemon falló hasta iniciar Docker Desktop. |
| PostgreSQL | 17.12. Proyecto `psmr-f11-4c14e19`, demo persistente `127.0.0.1:56431/psmr` y pruebas `127.0.0.1:55432/psmr_test` en tmpfs. Las instancias preexistentes de desarrollo no se usaron. |
| Aplicación | Vite 5517, Uvicorn 5800; proxy loopback; SonarQube recuperado en 9000. |
| Instalación | Base: `uv sync --locked --python 3.12` 18,92 s y `npm.cmd ci` 26,70 s, ambos 0. Candidato: `uv sync --locked` 0; `npm.cmd ci` 9,04 s, 0. Un intento de npm falló porque Vite mantenía `esbuild.exe` abierto; se detuvo sólo el proceso propio y se repitió. |
| Fuentes | SRS 1.2 del 25/09/2026, 99 páginas físicas y 24 CU; ambos SHA-256 coinciden con [el inventario](../../docs/requirements/source-inventory.md). |

Configuración de contenedores y credenciales aleatorias fuera del checkout. Los artefactos conservan identificadores de prueba y datos sintéticos, no contraseñas ni tokens.
