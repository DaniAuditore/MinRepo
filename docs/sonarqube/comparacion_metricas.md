# Comparación de las mediciones

| | Línea base | Posterior |
|---|---|---|
| Revisión | `98c071c2ff4030bb8e150baecbad90acbc462377` | `ec7863311504f82af342fb79f34ce5d396e82f9a` |
| Análisis SonarQube | `b7041854-4e3c-4136-9943-9da25f9857dd` | `7f5a2b38-30cd-43b1-bed5-9a09216c13c6` |
| Tarea CE | `bf0d90a3-c0de-45e7-9d70-61a576a191b4` | `91d9ad20-a51e-4376-b3a1-04d66210a1fe` |
| Procesado el 14 de diciembre de 2026, UTC−03 | 20:12:28 | 20:21:24 |
| Evidencia | [Dashboard](evidencias/inicial/dashboard.png) · [Métricas](evidencias/inicial/metricas.json) · [Gate](evidencias/inicial/quality_gate.json) | [Dashboard](evidencias/posterior/dashboard.png) · [Métricas](evidencias/posterior/metricas.json) · [Gate](evidencias/posterior/quality_gate.json) |

## Código global

| Métrica | Inicial | Posterior | Variación |
|---|---:|---:|---:|
| Bugs | 0 | 0 | 0 |
| Vulnerabilities | 0 | 0 | 0 |
| Code Smells | 141 | 139 | −2 |
| Coverage | 80,9 % | 81,1 % | +0,2 pp |
| Duplications | 0,6 % | 0,6 % | 0 pp |
| Maintainability Rating | A | A | Sin cambio |
| Security Rating | A | A | Sin cambio |
| Reliability Rating | A | A | Sin cambio |
| Quality Gate | OK | OK | Sin cambio de estado |
| Security Hotspots | 0 | 0 | 0 |
| Deuda técnica | 952 min | 940 min | −12 min |
| Líneas de código (NCLOC) | 5450 | 5451 | +1 |
| Complejidad ciclomática | 1052 | 1052 | 0 |
| Complejidad cognitiva | 562 | 560 | −2 |
| Líneas por cubrir | 2702 | 2704 | +2 |
| Líneas sin cubrir | 507 | 505 | −2 |
| Condiciones por cubrir | 795 | 795 | 0 |
| Condiciones sin cubrir | 160 | 157 | −3 |
| Cobertura de líneas | 81,2 % | 81,3 % | +0,1 pp |
| Cobertura de condiciones | 79,9 % | 80,3 % | +0,4 pp |

SonarQube resolvió H01 y H02 como `CLOSED/FIXED`; H03 sigue `OPEN`. El conjunto de IDs abiertos perdió exactamente H01 y H02, sin altas. Quedaron 16 Code Smells críticos, 65 mayores y 58 menores. La complejidad cognitiva de `version_content.py` bajó de 16 a 14. La duplicación usa bloques de código y permaneció en el mismo valor global tras centralizar un literal. La variación en deuda fue insuficiente para cambiar el rating A. [Estado por ID](evidencias/posterior/verificacion_issues.json) · [Complejidad de H01](evidencias/posterior/H01-complejidad.json) · [Definiciones de métricas](https://docs.sonarsource.com/sonarqube-community-build/user-guide/code-metrics/metrics-definition)

## Código nuevo y Quality Gate

El gate **Sonar way** conserva las mismas cuatro reglas configuradas y el mismo perfil. En la primera medición la API informó `OK` con `conditions: []`, sin métricas de código nuevo registradas. En la posterior aplicó tres condiciones: cobertura nueva 100,0 % frente al mínimo de 80 %, duplicación nueva 0,0 % frente al máximo de 3 % y cero issues nuevos frente al máximo de cero. No devolvió una condición evaluada para revisión de Security Hotspots. La definición efectiva en `main` fue una ventana de 30 días creada antes de ambas mediciones. El gate posterior tomó como inicio del periodo la fecha del primer análisis. La respuesta de configuración del proyecto sin parámetro de rama muestra la definición heredada `PREVIOUS_VERSION`; la respuesta explícita para `main` muestra `NUMBER_OF_DAYS=30`. [Configuración del gate](evidencias/posterior/config_gate.json) · [Periodo de la rama](evidencias/posterior/periodo_rama_main.json)

## Pruebas y atribución de la cobertura

| Suite | Inicial | Posterior |
|---|---:|---:|
| Backend unitarias | 162 | 164 |
| Integración PostgreSQL | 78 | 78 |
| BDD | 34 | 34 |
| Frontend Vitest | 46 | 46 |
| **Total aprobado** | **320** | **322** |
| Fallidas u omitidas | 0 | 0 |

Ruff, formato Python, ESLint, TypeScript y build pasaron. Se midió el efecto de la caracterización en una copia aislada del commit `70a0d7f`, con el código original y las pruebas nuevas. Las líneas cubiertas de Python pasaron de 1565/1840 a 1567/1840 y las ramas de 301/372 a 304/372. Con las fuentes corregidas, Python registró 1569/1842 líneas y 304/372 ramas. El frontend tuvo LCOV idéntico. El aumento global combina el efecto de ampliar verificaciones con las dos líneas instrumentadas y cubiertas que añadió el cambio de fuentes. [Cobertura con sólo caracterización](evidencias/correcciones/solo-caracterizacion-cobertura-python.xml) · [Cobertura Python posterior](evidencias/posterior/cobertura-python.xml)
