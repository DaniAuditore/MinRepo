# Cumplimiento académico — Avance 02

Contraste de la pauta original (secciones ii–iv, SHA-256 comprobado) con F11 del 11/12/2026. Revisión funcional `36a965bd440147876713c952db21df925fe08481`.

| Requisito de la pauta | Resultado | Evidencia | Estado | Observación |
|---|---|---|---|---|
| Implementar ≥40 % de CU | 10 CU objetivo con flujos disponibles; 9/24, 37,50 %, con aceptación local completa. | [CP/CT](../traceability/aceptacion-local-f11.md) | No acreditado íntegramente | CU-08 tiene dos CP parciales por conservación de certificados; CU-16 no suma. |
| TDD del alcance acreditado | Historial íntegro; nuevos ciclos de CU-18 y CU-23. | [Informe §3](avance-02-informe.md#3-evidencias-bdd-y-ciclos-tdd) | Evidenciado | No amplía el conteo funcional. |
| BDD ejecutable con Gherkin y glue | 28 escenarios de negocio + 1 de infraestructura, todos aprobados. | [BDD](../../evidence/final-validation/bdd-results.md) | Aprobado en el alcance comprobado | No cubre la variante certificada de CU-08. |
| Cobertura unitaria ≥70 % | Backend 85,05 % líneas / 80,91 % ramas; web 91,65 % / 78,95 %. | [Cobertura](../../evidence/final-validation/coverage-comparison.md) | Aprobado | Sólo unitarias. Líneas y ramas son contadores separados. |
| Integración entre componentes sin UI | 72 aprobadas con PostgreSQL. | [Integración](../../evidence/final-validation/integration-results.md) | Aprobado | Edge complementa la prueba de servicios. |
| SonarQube y propuestas de mejora | Gate aprobado, A/A/A, deuda Sonar 0 min, deuda residual explícita. | [Análisis](../../evidence/sonarqube/f11-local/README.md), [deuda](../../evidence/final-validation/debt-register.md) | Aprobado | El gate tiene un umbral de cobertura nueva más estricto que la pauta. |
| Cero bugs/vulnerabilidades Blocker o Critical | 0 en cada severidad. | [Hallazgos](../../evidence/sonarqube/f11-local/issues.json) | Aprobado | Según SonarQube, no auditoría exhaustiva. |
| Cobertura nueva ≥70 % | 84,5 %. | [Métricas](../../evidence/sonarqube/f11-local/metrics.json) | Aprobado | Meta interna de 85 % no alcanzada. |
| Duplicación nueva ≤3 % | 0,30468 %. | [Gate](../../evidence/sonarqube/f11-local/quality-gate.json) | Aprobado | Condición evaluada sin exenciones. |
| Repositorio y README reproducibles | Lockfiles, Compose, instrucciones y CI del candidato. | [README](../../README.md), [demo](demo-local.md), [CI](https://github.com/DaniAuditore/MinRepo/actions/runs/48807491138) | Preparado | Enviar enlace con SHA; `main` aún no contiene el producto. |
| Dashboard y exportación/resumen | Capturas reales global/nuevo y JSON. | [Sonar F11](../../evidence/sonarqube/f11-local/README.md) | Aprobado | Dashboard de loopback; las capturas son el respaldo accesible. |
| Informe PDF ≤30 páginas | Informe fuente actualizado con anexos enlazados. | [Informe](avance-02-informe.md) | Pendiente | Confirmar sección, exportar y contar páginas; no se verificó un PDF final. |
| Video ≤5 min | Guion 4:55 y tiempos locales medidos; grabación no realizada. | [Guion](avance-02-video.md) | Pendiente | Grabar ejecución de unitarias/integración, revisar duración y enlazar. |
