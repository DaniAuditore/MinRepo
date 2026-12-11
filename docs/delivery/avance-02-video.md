# Guion de video — Avance 02 (4:55)

Antes de grabar, abra tres terminales: unitarias, PostgreSQL aislado con `TEST_DATABASE_URL` ya exportada, y frontend. Abra la matriz y el dashboard local PSMR. Use únicamente cuentas y datos sintéticos durante la demostración.

| Tiempo | Pantalla y narración |
|---|---|
| 0:00–0:25 | Muestre `git rev-parse --short HEAD` y la [matriz](../traceability/avance-02.md). «El avance integra 10 de 24 casos: 41,67 %. CU-16 sigue parcial». |
| 0:25–1:25 | Lance unitarias de Python y Vitest en paralelo. Después muestre recuentos y cobertura de líneas y ramas por separado. |
| 1:25–2:35 | Ejecute integración y BDD. Mientras corren, explique CP-02-04 y el rechazo de guardar después de que expire una sesión durante un bloqueo. Muestre los resultados reales de las terminales. |
| 2:35–3:30 | Muestre el escenario `@CU08 @CT01`, sus pasos en `test_cu08_work.py` y los commits `5b337bc` → `ce57d7e`. Haga visible que el 409 no sobrescribe la revisión confirmada. |
| 3:30–4:30 | Abra SonarQube: Quality Gate, código nuevo frente a F00, cobertura, duplicación, bugs y vulnerabilidades. Muestre las cifras obtenidas y diferencie la cobertura de Sonar de la tabla unitaria. |
| 4:30–4:55 | Cierre en la matriz: mencione CU-16 parcial, las ramas backend bajo la meta y enlace a la rama y a las evidencias. |

Comandos desde la raíz:

```sh
git rev-parse --short HEAD
uv run --project backend --locked pytest backend/tests/unit --cov=backend/app --cov-config=backend/pyproject.toml --cov-branch --cov-report=term
npm --prefix frontend run coverage
```

Para integración y BDD, desde `backend`:

```sh
uv run --locked pytest tests/integration -q -rs
uv run --locked pytest tests/bdd -q -rs
```

Si necesita una demostración más breve después de mostrar las suites completas, ejecute `uv run --locked pytest tests/integration/test_version_work.py -q`. El guion no acredita una grabación ni reemplaza el video.
