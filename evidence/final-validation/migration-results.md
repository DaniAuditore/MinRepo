# Migraciones e integridad F11

11/12/2026 · PostgreSQL 17.12 · Windows · `36a965bd440147876713c952db21df925fe08481`, sin cambios a migraciones respecto de `4c14e19`.

- TCP comprobado en demo y prueba; `alembic upgrade head` en demo inicialmente vacía salió 0. `alembic current`, `alembic heads` y `alembic upgrade head --sql` salieron 0; único head `0009_task_progress_key`.
- `tests/integration/test_migration.py`, dentro de la suite de 72/0/0, ejecutó cinco tests: cadena vacía, restricciones de identidad, claves foráneas y límites temporales, descenso sobre base descartable y `0008` → `0009`. Este último conserva auditoría previa y comprueba la clave única de avance.
- Otras pruebas de integración verificaron unicidad de período, fuentes excluyentes para resolución, restricciones de fecha/año, inmutabilidad de revisiones y concurrencia bajo conexiones independientes. La demo tiene volumen propio y no se utilizó para resets o downgrades.

[JUnit de integración](junit-integration.xml) · [Comandos](commands.md).
