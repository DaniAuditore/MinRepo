# F12 — Cierre local de CU-08

**43/43 CP de alcance y 10/24 CU completos (41,67 %).** Revisión funcional `ac51229eb51b9003773e923dc769ea585b880e6a`. F11 permanece como antecedente: `36a965b`, 41/43 CP y 9/24 CU bajo el mismo criterio estricto.

## Aceptación de CU-08

| Caso (SRS 1.2) | Resultado observado en PostgreSQL y Gherkin | Estado |
|---|---|---|
| CP-08-01 (p. 62) | F1 guarda y vuelve a consultar r2; r1 permanece y el período sigue Editable. | APROBADO LOCALMENTE |
| CP-08-02 (p. 62) | F2 recibe 409 desde r1; se conserva Uno/r2, también bajo concurrencia. | APROBADO LOCALMENTE |
| CP-08-03 (p. 62) | F1 consulta la resolución; sin tarea recibe 403 y no cambia r1. La regresión de tarea suspendida también pasa. | APROBADO LOCALMENTE |
| CP-08-04 (pp. 62–63) | D1 crea Salud (201), figura en el catálogo (200). Un único evento `tag.create`; historial certificado idéntico al anterior. | APROBADO LOCALMENTE |
| CP-08-05 (p. 63) | F1 abre r3, guarda Agua y consulta r4, atribuida a F1. El certificado conserva r2, su autor, metadatos, referencia vigente y contexto C/E. Solo se audita `resolution_version.edited`. Pasa también sin certificado previo. | APROBADO LOCALMENTE |
| CP-08-06 (p. 63) | F1 no puede crear Salud (403), pero conserva acceso a Agua y puede aplicarla en la revisión asignada. | APROBADO LOCALMENTE |

[Gherkin](../../backend/tests/bdd/features/version_work.feature) · [Glue](../../backend/tests/bdd/steps/test_cu08_work.py) · [Integración](../../backend/tests/integration/test_certified_work.py) · [RED y GREEN observados](../tdd/f12-certified-work.md)

## Qué queda protegido

- Una **revisión ordinaria** guarda contenido y autoría; por sí sola no representa certificación.
- La **certificación sintética** preparada en PostgreSQL identifica un envío, que fija la revisión de su versión. El certificado guarda una instantánea C/E (nombre, ítem, Chile en Core Group, composición cuando corresponde, periodicidad y resumen); el contenido y las etiquetas se obtienen de la revisión referenciada. La prueba compara filas completas (IDs, contenido, contexto, actores y tiempos), referencia vigente y conteos antes y después.
- `0010_certified_history` aplica claves compuestas para impedir referencias cruzadas, admite certificados históricos múltiples, impone una certificación por envío y una referencia vigente opcional por versión. Una revisión de trabajo más reciente no cambia esa referencia. Las guardas SQL rechazan reescrituras y eliminaciones del historial. Se comprobó conservación del contexto tras cambiar el encabezado común y rechazo del downgrade con historial.

Fuentes privadas cotejadas por SHA-256: [inventario del SRS y la pauta](../../docs/requirements/source-inventory.md). Páginas consultadas: RF-08 (13), RN-05/06 (20), C/E (21–22), CU-08 (36), estado tras reapertura (39–40, 90 y 93), F-V (53), CP (62–63), CT (82), D.3 (89–90) y D.8 (93–94).

La **ejecución del flujo de certificación** queda diferida: CU-09, CU-11 y CU-12 no se completaron. CT-04 queda parcial por autorización de corrección, estadísticas que usen el certificado anterior y recertificación; CT-13 queda parcial por envío, certificación de la etiqueta y filtros sobre certificados autorizados. CU-16 sigue parcial; sus cuatro CP de calendario se registran aparte.

## Resultados reproducibles

Windows, PostgreSQL 17.12 aislado. Sin fallos ni omisiones en la regresión final. Las suites dependientes de la misma base se ejecutaron en secuencia.

| Desde | Comando | Resultado |
|---|---|---|
| Raíz | `uv run --project backend --locked pytest backend/tests/unit --cov=backend/app --cov-config=backend/pyproject.toml --cov-branch --cov-report=term --cov-report=xml:backend/coverage.xml -q` | **162 aprobadas**, 7,43 s; 1.565/1.840 líneas (**85,05 %**), 301/372 ramas (**80,91 %**). |
| `backend` | `uv run --locked pytest tests/integration -q -rs` | **78 aprobadas**, 52,41 s. Incluye autorización, edición concurrente, idempotencia, suspensión y trazabilidad en la suite completa. |
| `backend` | `uv run --locked pytest tests/bdd -q -rs` | **34 aprobadas**, 21,82 s; seis escenarios de CU-08. |
| `frontend` | `npm.cmd run coverage` | **46 aprobadas**, 11,60 s; 549/599 líneas (**91,65 %**), 334/423 ramas (**78,95 %**). |
| `backend` | `uv run --locked ruff check .`; `uv run --locked ruff format --check .` | Aprobados, 105 archivos conformes. |
| `frontend` | `npm.cmd run lint`; `npm.cmd run typecheck`; `npm.cmd run build` | ESLint, TypeScript y build aprobados. |
| `backend` | `uv run --locked alembic heads`; `uv run --locked alembic upgrade head --sql`; `uv run --locked alembic upgrade head`; `uv run --locked alembic current` | Head único `0010_certified_history`. Upgrade real desde base vacía en fixtures; de `0009` con datos previos en `test_certification_upgrade_from_0009_preserves_existing_rows` y en el entorno demo aislado. SQL offline y Compose verificados. |

**320 pruebas aprobadas.** La cobertura se obtuvo exclusivamente de las suites unitarias, con las mismas herramientas y denominadores.

**Navegador:** Edge 158.0.4370.61, en la base sintética de demostración, separada de PostgreSQL de pruebas. Dirección creó una etiqueta (201) y la vio en el catálogo (200); asignó tarea de versión (201). Funcionario abrió el editor (200), aplicó la etiqueta y guardó (200); la reconsulta devolvió r4 y el autor correctos, desde r3. Cero errores de página. [Catálogo](browser-catalog.png) · [Edición](browser-edit.png). La preservación del certificado se acredita en integración y BDD, independientemente de este recorrido visual.

**SonarQube:** [exportaciones y capturas F12](../sonarqube/f12-local/README.md).

## Revisión y entrega

[Comparación hacia `feature/avance-02`](https://github.com/DaniAuditore/MinRepo/compare/feature/avance-02...team/final-validation) · [CI de la rama](https://github.com/DaniAuditore/MinRepo/actions?query=branch%3Ateam%2Ffinal-validation) · [Informe](../../docs/delivery/avance-02-informe.md) · [Guion](../../docs/delivery/avance-02-video.md).

Para revisar el cierre: `cc03736..891ba01` (RED), `891ba01..ac51229` (GREEN) y la documentación posterior. El PR de consolidación conserva la historia previa; su comparación contra `feature/avance-02` incluye F01–F11. No existe un issue aprobado para el PR al verificar GitHub. Confirmar la sección de portada, revisar el PDF de máximo 30 páginas, grabar el video de hasta cinco minutos y enlazar ambos al entregar. La etiqueta definitiva requiere autorización.

**Borrador de PR:** «Avance 02: cierre F12 de CU-08 y aceptación local». Base `feature/avance-02`, origen `team/final-validation`. Resumen: persistir la relación versión–envío–certificación sin habilitar nuevos flujos y acreditar los dos CP pendientes. Revisar la migración con las pruebas de integridad, luego los escenarios CP-08-04/05 y finalmente la trazabilidad y métricas. El RED y el GREEN forman un único ciclo de revisión; la rama candidata conserva ambos commits.
