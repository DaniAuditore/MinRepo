# BDD F11

11/12/2026 · `36a965bd440147876713c952db21df925fe08481` · Windows/PostgreSQL aislado. `uv run --locked pytest tests/bdd -q -rs` con [opciones de evidencia](commands.md): salida **0**, **29 aprobados / 0 fallidos / 0 omitidos**, **16,98 s**. [JUnit](junit-bdd.xml).

28 escenarios de negocio y uno de infraestructura. El glue Gherkin en español ejecuta la aplicación; los identificadores y [cobertura por CP/CT](../../docs/traceability/aceptacion-local-f11.md) se mantienen separados del conteo de escenarios. La pasada base con el puerto admitido también dio 29/0/0.
