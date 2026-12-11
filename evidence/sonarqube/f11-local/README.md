# SonarQube local — F11

**Quality Gate aprobado** para `36a965bd440147876713c952db21df925fe08481`, análisis `fbab05db-f6bc-48c1-952c-b8a62c9123ce`, 11/12/2026 11:55 (UTC−03). Proyecto `PSMR`, Community Build 26.12.0.136340, modo MQR.

| Métrica | Global | Código nuevo |
|---|---:|---:|
| Cobertura combinada | 84,5 % | 84,5 % |
| Líneas | 86,0 % | 85,9 % |
| Ramas | 79,9 % | 80,0 % |
| Duplicación | 0,6 % | 0,30468 % |
| Hallazgos abiertos | 0 | 0 |

Cero bugs, vulnerabilidades, Code Smells, Security Hotspots, Blocker y Critical. Fiabilidad, seguridad y mantenibilidad A/A/A; deuda estimada: 0 min. El gate evaluó los tres umbrales (80 % de cobertura nueva, 3 % de duplicación nueva, cero hallazgos nuevos); `ignoredConditions=false`. Meta interna de 85 % de cobertura nueva: queda a 0,5 puntos.

## Línea base e importación

Se recuperó la instancia original (estado `UP`), cuyo análisis original `119f8675-e1d1-402b-9092-5a079cf3c5bd` corresponde a F00 `afd9cea6de55c92eaa6d7be3ed6ddb1d0b83bbbb`. La API confirmó `SPECIFIC_ANALYSIS` en `main`; no fue necesario volver a crear la línea base. La rama `main` de Sonar es el nombre de la rama analítica, distinto de la rama predeterminada de Git.

El scanner corrió en la red Compose original, con un clon separado, sólo los dos informes unitarios copiados y un token de análisis revocado después de la ejecución. El primer intento (sintaxis de argumentos en PowerShell) terminó antes de analizar y su token también se revocó. Extractos de la ejecución que sí terminó, salida 0:

```text
Sensor Cobertura Sensor for Python coverage [python]
Parsing report '/usr/src/backend/coverage.xml'
Sensor Cobertura Sensor for Python coverage [python] (done)
Analysing [/usr/src/frontend/coverage/lcov.info]
QUALITY GATE STATUS: PASSED
EXECUTION SUCCESS
```

## Dashboard y exportaciones

[Código nuevo](dashboard-new.png) y [código global](dashboard-overall.png) son capturas nuevas de Edge. Se contrastaron visualmente `Passed`, 84,5 %, duplicación nueva mostrada como 0,3 % (API: 0,30468 %), 0,6 % global, cero hallazgos y A/A/A. La advertencia del dashboard sobre el análisis limitado de seguridad de Community Build sigue visible.

[Métricas](metrics.json) · [Gate](quality-gate.json) · [Hallazgos](issues.json) · [Análisis](analyses.json) · [Línea base](new-code-baseline.json). La [captura de F10](../final/dashboard.png) se inspeccionó por separado: mostraba 82,5 % y 0,31 % de duplicación nueva. No acredita F11.
