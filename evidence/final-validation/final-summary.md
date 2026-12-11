# F11 — aceptación local con obligaciones normativas pendientes

**Revisión funcional:** `36a965bd440147876713c952db21df925fe08481` · **Base:** `4c14e199debc470a7294a3d124d47c9530f3559f` · **Fecha:** 11/12/2026.

El candidato técnico aprobó **309 pruebas** locales (162 backend unitarias, 72 integración PostgreSQL, 29 BDD y 46 frontend), [CI](https://github.com/DaniAuditore/MinRepo/actions/runs/48807491138) y [Quality Gate](../sonarqube/f11-local/README.md). F11 acredita **41/43 CP**, dos parciales por preservación de certificados, y 3 CT completos, 6 parciales y 5 diferidos. La verificación estricta acredita **9/24 CU completos**, no los 10/24 que F10 reportó dentro de su alcance implementado. CU-16 queda parcial. No se declara versión académica final.

- [Entorno](environment.md) · [Comandos](commands.md) · [Migraciones](migration-results.md).
- [Unitarias](unit-results.md) · [Integración](integration-results.md) · [BDD](bdd-results.md) · [Cobertura](coverage-comparison.md).
- [Aceptación](acceptance-results.md) · [Matriz CP/CT](../../docs/traceability/aceptacion-local-f11.md) · [Navegador](browser-results.md) · [Seguridad](security-checks.md).
- [Observaciones y deuda](debt-register.md) · [Pauta académica](../../docs/delivery/cumplimiento-avance-02.md) · [Demo](../../docs/delivery/demo-local.md).

## Git y consolidación

El worktree separado conservó `.atl/`. PR #1 (`518eaab`) y #3 (`5751b51`) son ancestros de la revisión; #2 (`ef7e701`) no lo es y sólo se preservan las adaptaciones ya incorporadas (`021d9ff` y la prueba de suspensión). No volver a fusionar esos PR. La rama `feature/avance-02` es ancestro del candidato, por lo que un PR de `team/final-validation` puede conservar todos los ciclos con merge sin squash/rebase. [Comparación en GitHub](https://github.com/DaniAuditore/MinRepo/compare/feature/avance-02...team/final-validation).

Para un enlace visible al profesor mientras `main` siga con el commit inicial, usar [el SHA funcional](https://github.com/DaniAuditore/MinRepo/tree/36a965bd440147876713c952db21df925fe08481) y el enlace de la rama con las evidencias. La etiqueta `avance-02-v1.0` debe quedar pendiente de aprobación; si se resuelve el criterio académico sin cambiar el código, proponer el commit de entrega que incorpora estas evidencias sobre `36a965b`. Si cambia el código, repetir regresión y análisis para el nuevo SHA.
