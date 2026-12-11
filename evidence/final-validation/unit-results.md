# Unitarias F11

11/12/2026 · Windows · `36a965bd440147876713c952db21df925fe08481`.

| Suite | Comando | Salida | Aprobadas / fallidas / omitidas | Tiempo | Evidencia |
|---|---|---:|---:|---|---|
| Backend | Pytest `tests/unit` con `--cov-branch` y XML; [comando exacto](commands.md) | 0 | 162 / 0 / 0 | 10,50 s de comando; 5,80 s de Pytest | [JUnit](junit-unit.xml) |
| Frontend | `npm.cmd run coverage` desde `frontend` | 0 | 46 / 0 / 0 | 7,52 s de Vitest | [Contadores](coverage-comparison.md), LCOV importado por Sonar |

Las unitarias frontend sustituyen la red; la persistencia se verificó aparte. No se silenciaron advertencias; `StarletteDeprecationWarning` se trató como error y no se emitió en la ejecución final.
