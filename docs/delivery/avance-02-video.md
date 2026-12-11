# Guion de video — Avance 02 (4:55)

Antes de grabar, deje listo PostgreSQL aislado y abra dos terminales, la matriz y el dashboard local PSMR. Use únicamente cuentas y datos sintéticos. Mantenga la URL de conexión, la contraseña y el token fuera de la captura. Compruebe la revisión funcional `ddc7977e908811eaf27bbd05095ce2d4040f67ff` y el SHA de `team/recovery-integration` que se enviará al evaluador.

| Tiempo | Pantalla y narración |
|---|---|
| 0:00–0:25 | Muestre `git rev-parse --short HEAD` y la [matriz](../traceability/avance-02.md). «El avance integra 10 de 24 casos: 41,67 %. CU-16 sigue parcial». |
| 0:25–1:15 | Lance unitarias de Python y Vitest en paralelo. Muestre las 139 unitarias Python, las 40 React y las cifras de líneas y ramas por separado. |
| 1:15–2:25 | Ejecute integración y BDD en secuencia sobre la misma base. Mientras corren, explique CP-02-04 y el guardado que se revierte tras expirar la sesión durante un bloqueo. Muestre 70 pruebas de integración y 29 escenarios BDD aprobados. |
| 2:25–3:30 | Muestre el escenario `@CU08 @CT01` y cómo el glue inspecciona las revisiones persistidas. Abra `b3a55e7` → `a7554a1` y explique por qué el reintento de avance deja un evento. |
| 3:30–4:30 | Abra SonarQube y muestre el gate aprobado, 82,5 % de cobertura nueva y 0,31 % de duplicación nueva frente a F00. Muestre los cero hallazgos y las exportaciones JSON. |
| 4:30–4:55 | Cierre con 10/24, CU-16 parcial, y señale el SHA, la rama y las evidencias. |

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

Ensayo cronometrado en F10, con dependencias y PostgreSQL preparados: backend unitario 3,82 s, Vitest 3,99 s, integración 18,56 s, BDD 6,03 s. Los tiempos corresponden a las ejecuciones de las herramientas en el equipo local. Explique o muestre el glue mientras se ejecutan y deje el dashboard listo antes de grabar. El guion está preparado y la grabación sigue pendiente.
