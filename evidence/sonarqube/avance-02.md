# SonarQube — Avance 02

**Quality Gate: no aprobado.** El código nuevo tiene **73,5 %** de cobertura: supera el **70 %** de la rúbrica, pero queda por debajo del **80 %** del gate configurado. Las demás condiciones del gate aprobaron; no se modificaron sus umbrales.

| Métrica | Global | Código nuevo |
|---|---:|---:|
| Cobertura SonarQube | 73,6 % | 73,5 % |
| Cobertura de líneas / ramas (SonarQube) | 76,4 % / 64,6 % | — |
| Duplicación | 0,7 % | 0,34 % |
| Bugs / vulnerabilidades | 0 / 0 | — |
| Hallazgos abiertos Blocker / Critical | 0 / 0 | — |
| Hallazgos nuevos | — | 0 |
| Code smells / hotspots de seguridad | 0 / 0 | — |
| Fiabilidad / seguridad / mantenibilidad | A / A / A | — |
| Deuda técnica (`sqale_index`) | 0 min | — |

`—`: métrica no incluida en este resumen; no significa cero. La cobertura Sonar utiliza un denominador diferente del [reporte unitario por lenguaje](../coverage/recovery.md).

## Revisión y base

- Proyecto `PSMR`, SonarQube Community Build `26.12.0.136340`, SonarScanner CLI `8.5.0.16571`. Análisis final `1ced7103-9b7c-46b4-b318-da78919fe389`, 11/12/2026 02:03 UTC, versión `0.2.0`, SHA `2730c46f89c6ba2dafb4e90fe75f2fc9db93e5c6`.
- Código nuevo frente al análisis F00 `119f8675-e1d1-402b-9092-5a079cf3c5bd`, revisión `afd9cea6de55c92eaa6d7be3ed6ddb1d0b83bbbb`, definición `SPECIFIC_ANALYSIS` en la rama principal del proyecto Sonar. El SHA analizado corresponde a `team/recovery-integration` en Git.
- El scanner importó `backend/coverage.xml` y `frontend/coverage/lcov.info`; publicó el informe y terminó con código 3 debido al gate. La revisión y los valores se confirmaron en `api/project_analyses/search`, `api/qualitygates/project_status`, `api/measures/component` y `api/issues/search`. [Dashboard local](http://127.0.0.1:9000/dashboard?id=PSMR) (requiere acceso a la instancia).

## Hallazgos corregidos

La primera ejecución consolidada (`021d9ff`) reportó cinco Blocker `typescript:S2699` por pruebas donde solo se esperaba un selector y un Major `python:S8495` por una tupla de tamaño variable en la política de visibilidad. El commit `046150d` hizo explícitas las aserciones de rechazo y mantuvo la política con una tabla de roles. El segundo análisis confirmó **cero hallazgos abiertos** y dejó como única condición incumplida la cobertura nueva del 80 %.

Comando desde un clon de la revisión, con los dos informes copiados y el token temporal exportado en el proceso:

```sh
docker compose --profile quality run --rm --no-deps scanner \
  -Dsonar.working.directory=/tmp/psmr-scan -Dsonar.qualitygate.wait=true \
  -Dsonar.projectVersion=0.2.0 -Dsonar.scm.revision=2730c46f89c6ba2dafb4e90fe75f2fc9db93e5c6
```

El token se revocó después de cada ejecución. El análisis de secretos avisó que solo examinó archivos asociados a lenguajes; la detección estática no constituye una auditoría completa. Mejora prioritaria: cubrir ramas de autorización y validación de mayor riesgo con pruebas unitarias dirigidas, conservando la regresión de PostgreSQL.
