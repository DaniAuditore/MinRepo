# Integración autenticada de F02/F03

El merge `c15a3d0` preservó los ciclos de Martín y unió las dos historias de Alembic en `0005_integrate_identity_records`. Las pruebas nuevas cruzan RF-04–07 y el límite de sesión del ADR 007 mediante cookies reales y PostgreSQL.

- **RED:** desde `backend`, `uv run --locked pytest -q tests/integration/test_authenticated_records.py`, con `TEST_DATABASE_URL` aislada: 2 fallos esperados. Los routers respondieron 401 incluso con una sesión real: faltaba aplicar CSRF y conectar una autorización transaccional.
