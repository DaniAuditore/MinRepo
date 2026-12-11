# Guion de video — Avance 02 (4:55)

Antes de grabar, prepare la [demo Windows](demo-local.md), dos terminales, la matriz y el dashboard local PSMR. Use datos sintéticos y mantenga las credenciales fuera de la captura. Compruebe `ac51229eb51b9003773e923dc769ea585b880e6a` como revisión funcional de `team/final-validation` y que la demo esté migrada a `0010_certified_history`.

| Tiempo | Pantalla y narración |
|---|---|
| 0:00-0:25 | Muestre `git rev-parse --short HEAD`, la revisión funcional y el [cierre F12](../../evidence/f12/README.md): 43/43 CP y 10/24 CU. |
| 0:25-1:15 | Lance unitarias en paralelo: 162 Python, 46 React. Muestre líneas y ramas por separado. |
| 1:15-2:40 | Ejecute integración (78) y BDD (34) en secuencia. Mientras corren, explique cómo F1 edita r3 mientras el certificado conserva r2. |
| 2:40-3:30 | Muestre `@CU08 @CP08_04`, `@CP08_05`, el RED `891ba01` y el GREEN `ac51229`. Abra las capturas de catálogo y revisión asignada. |
| 3:30-4:30 | Abra SonarQube; muestre gate aprobado, 84,5 % de cobertura y 0,29172 % de duplicación en código nuevo frente a F00, cero hallazgos y A/A/A. |
| 4:30-4:55 | Cierre con 41,67 %, CI y enlaces. CU-16, CT-04 y CT-13 siguen parciales; la fixture representa una certificación sintética persistida, no el flujo completo. |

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

Mediciones F12: backend 7,43 s y Vitest 11,60 s en sus runners, integración 52,41 s y BDD 21,82 s. Deje servicios listos; integración más BDD tomó unos 74 s en esta máquina. El guion está preparado y la grabación sigue pendiente.
