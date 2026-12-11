# F12 — Preservación del certificado en CU-08

RF-08.4–6, CP-08-04/05 y RN-05/06; SRS 1.2, pp. 13, 20, 36, 62–63, 89–90 y 93–94. La persistencia se prueba como dependencia de CU-08. No acredita envío, certificación, reapertura ni estadísticas como flujos.

## RED observado en PostgreSQL

En `team/final-validation` sobre `cc03736`, desde `backend`, con `TEST_DATABASE_URL` apuntando a `psmr_test` de PostgreSQL 17.12 aislado:

- `uv run --locked pytest tests/integration/test_certified_work.py tests/integration/test_migration.py -k 'cp_08 or certified_history or certification_upgrade' -q --tb=short`: **3 fallos, 2 errores de preparación y 5 deseleccionadas**. Faltaban la tabla `version_submission`, la columna `current_certification_id` y el head esperado; las migraciones existentes sí se ejecutaron. La prueba previa `test_version_work.py` dio **7 aprobadas** en el mismo PostgreSQL.
- `uv run --locked pytest tests/bdd/steps/test_cu08_work.py -q --tb=line`: **2 fallos y 1 aprobado**. Ambos CP nuevos fallaron al persistir el envío de la revisión (`UndefinedTable`); CT-01 aprobó. Se registraron luego las dos marcas nuevas de pytest.
