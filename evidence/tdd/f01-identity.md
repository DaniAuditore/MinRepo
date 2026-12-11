# F01 — Identidad

## Sesión y administración de cuentas

RF-01 / CP-01-01–03 y RF-02 / CP-02-01–03. CP-02-04 se ejercita únicamente para revocación y conservación de autoría; la suspensión y el rechazo de guardado siguen pendientes. CP-02-02 reproduce el escenario del Anexo C, p. 86.

- **RED:** desde `backend`, `uv run --locked pytest -xq tests/integration/test_identity.py tests/bdd/steps/test_identity_scenarios.py`: 1 fallo esperado; `GET /api/auth/me` devolvió 404 en lugar de 401. Se detuvo en la primera falla.
- **GREEN:** desde `backend`, `uv run --locked pytest -q` con `TEST_DATABASE_URL` aislada: 26 aprobadas (incluye 2 escenarios BDD), una advertencia preexistente del adaptador HTTP de pruebas. `uv run --locked ruff check .`: aprobado.

## Interfaz de autenticación y cuentas

- **RED:** desde `frontend`, `npm run test -- --run tests/Identity.test.tsx`: 2 fallos esperados; no se renderizaban el formulario de acceso ni la administración de cuentas.
