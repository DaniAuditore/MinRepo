# SonarQube — candidato F10

**Quality Gate aprobado.** Proyecto `PSMR`, Community Build `26.12.0.136340`, scanner `8.5.0.16571`. Revisión de código `ddc7977e908811eaf27bbd05095ce2d4040f67ff`, versión `0.2.0`, análisis `0562a524-e321-4286-8566-c921cdb6bf77`, 11/12/2026 a las 00:46 de Chile continental.

| Medida | Global | Código nuevo |
|---|---:|---:|
| Cobertura combinada de SonarQube | 82,4 % | 82,5 % |
| Cobertura de líneas | 84,2 % | 84,3 % |
| Cobertura de ramas | 76,6 % | 76,8 % |
| Líneas duplicadas | 0,6 % | 0,30935 % |
| Hallazgos abiertos | 0 | 0 |
| Bugs, vulnerabilidades, code smells y hotspots | 0 en cada categoría | |
| Ratings de fiabilidad, seguridad y mantenibilidad | A / A / A | |
| Deuda estimada por SonarQube | 0 min | |

Los umbrales del gate siguen en 80 % de cobertura nueva, 3 % de duplicación nueva y cero hallazgos nuevos. El scanner confirmó la importación del XML de unitarias Python y el LCOV de unitarias React/TypeScript. La [cobertura unitaria por lenguaje](../../coverage/release-hardening.md) usa otros contadores.

## Línea base

Se reconstruyó F00 en una instancia aislada porque el análisis original `119f8675-e1d1-402b-9092-5a079cf3c5bd` pertenecía a otra instancia. El nuevo análisis `3cc91d64-2fbf-46f5-9cbf-dbe6c33c0275` usa el mismo código `afd9cea6de55c92eaa6d7be3ed6ddb1d0b83bbbb`, versión `0.1.0`, fecha de línea base registrada por el scanner `2026-12-10T00:00:00Z` y 85,1 % de cobertura global. La definición es `SPECIFIC_ANALYSIS` en la rama principal analítica.

El análisis utilizó un clon separado con los dos informes de cobertura. Los tokens temporales se revocaron después de cada análisis. La versión previa de integración y sus métricas siguen en el [resumen histórico](../avance-02.md).

La advertencia del dashboard corresponde al análisis de secretos limitado a archivos asociados con lenguajes. El scanner también registró advertencias sobre el directorio temporal y el vencimiento del token. SonarQube confirmó el gate con `ignoredConditions=false`.

## Evidencias exportadas

- [Métricas JSON](metrics.json) y [estado del gate JSON](quality-gate.json).
- [Hallazgos abiertos JSON](issues.json), [revisiones analizadas JSON](analyses.json) y [definición de código nuevo JSON](new-code-baseline.json).
- [Captura del dashboard](dashboard.png) en la instancia de F10.
- [Dashboard local](http://127.0.0.1:9000/dashboard?id=PSMR). Requiere acceso a la instancia. Las exportaciones se pueden revisar desde el repositorio.
