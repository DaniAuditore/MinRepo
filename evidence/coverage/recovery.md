# Cobertura exclusivamente unitaria — Avance 02

Código funcional consolidado en `2730c46`. La guarda de inmutabilidad se verifica por integración; el informe unitario mide todo `backend/app` y `frontend/src`. Las cifras no incluyen integración, BDD ni pruebas de navegador.

| Suite | Pruebas | Líneas | Ramas |
|---|---:|---:|---:|
| Pytest, `backend/tests/unit` | 125 | 1.339/1.815 · **73,77 %** | 197/364 · **54,12 %** |
| Vitest, `frontend/tests` | 36 | 492/572 · **86,01 %** | 293/394 · **74,36 %** |

Desde la raíz:

```sh
uv run --project backend --locked pytest backend/tests/unit --cov=backend/app --cov-config=backend/pyproject.toml --cov-branch --cov-report=term-missing --cov-report=xml:backend/coverage.xml --junitxml=backend/reports/unit.xml
npm --prefix frontend run coverage
```

La cobertura de líneas supera el 70 % en ambos lados. Las ramas backend quedan bajo el 70 % recomendado y bajo la meta interna de 80 %: parte del control de transacciones, bloqueos, permisos y restricciones SQL se verifica con PostgreSQL real en suites separadas; esas ejecuciones no elevan esta tabla. Ningún módulo de aplicación fue excluido. Los valores de SonarQube usan su propia métrica y denominador.
