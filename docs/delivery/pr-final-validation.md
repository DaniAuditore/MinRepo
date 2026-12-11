# PR preparado: validación local F11

**Base:** `feature/avance-02` · **Head:** `team/final-validation` · [Comparar en GitHub](https://github.com/DaniAuditore/MinRepo/compare/feature/avance-02...team/final-validation).

## Resumen

- Consolida la rama de recuperación y conserva el historial TDD. Corrige el UUID perdido en reintentos de avances y la respuesta de historial inaccesible.
- Actualiza ESLint y el transporte de TestClient mediante cambios acotados. Amplía pruebas de autorización, proyección y decisiones persistidas.
- Adjunta la matriz local, capturas reales, mediciones y exportaciones Sonar. El bloqueo académico queda explícito.

## Verificación del candidato

`36a965bd440147876713c952db21df925fe08481`: 309 pruebas locales (162 unitarias backend, 72 integración, 29 BDD y 46 frontend), 0 fallos u omisiones; head Alembic `0009_task_progress_key`. [CI aprobado](https://github.com/DaniAuditore/MinRepo/actions/runs/48807491138).

Backend 85,05 % líneas / 80,91 % ramas; web 91,65 % / 78,95 %; trazabilidad 86,54 % / 76,19 %. Sonar: gate aprobado, 84,5 % cobertura nueva, 0,30468 % duplicación nueva, A/A/A y cero hallazgos abiertos. [Evidencias](../../evidence/final-validation/final-summary.md).

**41/43 CP aprobados, 2 parciales por preservación de certificados**. CU-08/CU-16 parciales. CT: 3 aprobados, 6 parciales y 5 diferidos. Ninguna certificación nueva, sin cambios de esquema. Pendientes: resolver aceptación académica, PDF y video; metas internas frontend ramas y cobertura Sonar nueva.

## Integración y demostración

Conservar todos los commits: no squash ni rebase. Los PR #1 y #3 ya están incorporados; #2 contiene cambios adaptados y no debe integrarse íntegro. [README](../../README.md) y [demo Windows](demo-local.md): iniciar PostgreSQL aislado, migrar a head, iniciar backend/Vite y abrir Sonar local. Mantener enlace permanente al SHA funcional para el evaluador.

Este borrador no autoriza fusión, cierre de PR ajenos, cambio de rama predeterminada ni publicación de `avance-02-v1.0`.
