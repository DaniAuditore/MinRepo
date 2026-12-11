# Guion de video — Avance 02 (4:55)

Antes de grabar, prepare la [demo Windows](demo-local.md), dos terminales, la matriz y el dashboard local PSMR. Use datos sintéticos y mantenga las credenciales fuera de la captura. Compruebe `36a965bd440147876713c952db21df925fe08481` como revisión funcional de `team/final-validation`.

| Tiempo | Pantalla y narración |
|---|---|
| 0:00-0:25 | Muestre `git rev-parse --short HEAD` y la [matriz](../traceability/aceptacion-local-f11.md). Diez CU objetivo, 41/43 CP aprobados. Explique la variante de certificado de CU-08. |
| 0:25-1:15 | Lance unitarias en paralelo: 162 Python, 46 React. Muestre líneas y ramas por separado. |
| 1:15-2:25 | Ejecute integración (72) y BDD (29) en secuencia. Mientras corren, explique CP-02-04: suspensión, revocación y autoría anterior. |
| 2:25-3:30 | Muestre `@CU08 @CT01`, cómo el glue revisa PostgreSQL y el ciclo `e645753` → `ab6e326` → `9db15d1`. Use la captura del reintento para mostrar un único avance. |
| 3:30-4:30 | Abra SonarQube; muestre gate aprobado, 84,5 % y 0,30468 % de código nuevo frente a F00, 0 hallazgos, A/A/A y exportaciones. |
| 4:30-4:55 | Cierre con 9/24 acreditados, CU-08/CU-16 parciales, SHA de código, CI y evidencias. |

Comandos desde la raíz:

```sh
git rev-parse --short HEAD
uv run --project backend --locked pytest backend/tests/unit --cov=backend/app --cov-config=backend/pyproject.toml --cov-branch --cov-report=term
npm.cmd --prefix frontend run coverage
```

Para integración y BDD, desde `backend`:

```sh
uv run --locked pytest tests/integration -q -rs
uv run --locked pytest tests/bdd -q -rs
```

Mediciones F11: backend 10,50 s de comando, Vitest 7,52 s en runner, integración 35,53 s y BDD 16,98 s. Deje servicios listos; integración más BDD ~53 s en esta máquina. El guion está preparado y la grabación sigue pendiente.
