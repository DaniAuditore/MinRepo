# Estrategia de integración híbrida

El riesgo principal en MinRepo es que el controlador informe éxito mientras la base conserva una operación incompleta o incoherente. Se contrastará la respuesta con una lectura posterior desde otra transacción, incluidos los efectos sobre el historial y la auditoría. El alcance son cuatro operaciones de servidor con datos sintéticos.

## Frente ascendente · Bottom-Up

Pytest actuará como controlador de prueba de `SqlRecordsStore` en PostgreSQL 17. Se comprobarán la clave única de período, la referencia compuesta a sesión y año, el rollback y la revisión inicial. Después se añadirá `records.service.add_period` para validar el alta y su auditoría en la misma transacción.

## Frente descendente · Top-Down

Desde FastAPI se enviará un alta de período válida. Se mantendrán el controlador, el servicio, las reglas y el traductor de errores. Un sustituto acotado del acceso transaccional devolverá un actor autorizado y una resolución ausente. Se verificará la consulta del ID y el 404. Se repetirá el frente ascendente como regresión. Estos controles de diagnóstico quedan fuera del recuento de ocho casos.

## Convergencia y criterio de salida

El cliente ASGI invocará la aplicación completa, con sesiones de servidor, repositorios, SQLAlchemy, Alembic y PostgreSQL reales. Se exigirán cuatro éxitos y cuatro errores, sin omisiones. El único fallo inyectado en esta fase será una excepción diferida de PostgreSQL durante el ingreso. Se comprobará expresamente que se alcanzó el commit.

- **CU-01.** Un ingreso válido seguido de fallo al confirmar (500) permite observar el rollback y la ausencia de cookie. Profundiza más en la persistencia que una cuenta desconocida.
- **CU-05.** La aprobación crea un registro y su primera versión. Una segunda aprobación incompatible (409) obliga a consultar la decisión y los enlaces existentes.
- **CU-08.** Dos responsables con tareas vigentes permiten aislar el conflicto por revisión obsoleta (409) y comprobar que el historial no se sobrescribe.
- **CU-07.** Una combinación repetida (409) alcanza la restricción de unicidad de PostgreSQL. Un ID ausente terminaría antes de insertar.

Se repetirá la suite en orden inverso y se comparará el conjunto previo de pruebas unitarias, de integración y BDD con la línea base. Cuatro cambios temporales medirán la capacidad de detectar defectos concretos. No se incorporan interfaz gráfica, servicios externos, mensajería ni trabajos programados.
