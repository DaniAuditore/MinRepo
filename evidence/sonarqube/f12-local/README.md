# SonarQube local — F12

**Quality Gate aprobado** para `ac51229eb51b9003773e923dc769ea585b880e6a`, análisis `683217fa-52b8-436a-8e2e-3ee4c1522bb3`, 11/12/2026 a las 12:47 (UTC−03). Instancia PSMR Community Build 26.12.0.136340, modo MQR.

| Métrica | Global | Código nuevo |
|---|---:|---:|
| Cobertura combinada | 84,5 % | 84,5 % |
| Líneas | 86,0 % | 85,9 % |
| Ramas | 79,9 % | 80,0 % |
| Duplicación | 0,6 % | 0,29172 % |
| Hallazgos abiertos | 0 | 0 |

Fiabilidad, seguridad y mantenibilidad A/A/A; cero Blocker, Critical, bugs, vulnerabilidades, Code Smells y Security Hotspots. Gate sin cambios: nueva cobertura ≥80 %, duplicación nueva ≤3 %, cero hallazgos nuevos; `ignoredConditions=false`.

Se analizó un checkout del SHA funcional con informes unitarios nuevos (`backend/coverage.xml` y `frontend/coverage/lcov.info`). El scanner registró la importación de ambos y `QUALITY GATE STATUS: PASSED`; terminó con salida 0 y se revocó el token temporal. La línea base sigue siendo el análisis F00 `119f8675-e1d1-402b-9092-5a079cf3c5bd` sobre `afd9cea6de55c92eaa6d7be3ed6ddb1d0b83bbbb`, en modo `SPECIFIC_ANALYSIS`. El alcance de `sonar-project.properties` se mantuvo: fuentes de aplicación y UI y sus suites; las migraciones se verifican contra PostgreSQL y no forman parte de esa cobertura.

[Dashboard de código nuevo](dashboard-new.png) · [Dashboard global](dashboard-overall.png) · [Métricas](metrics.json) · [Gate](quality-gate.json) · [Hallazgos](issues.json) · [Análisis](analyses.json) · [Línea base](new-code-baseline.json) · [Antecedente F11](../f11-local/README.md)
