# Hallazgos seleccionados

En la línea base de `PSMR-FORO` se detectaron 141 Code Smells. SonarQube reportó cero Bugs, Vulnerabilities y Security Hotspots en el alcance configurado. Se seleccionaron tres issues críticos que afectan las reglas de edición y la consulta de trazabilidad.

| ID | Tipo y gravedad | Regla | Ubicación inicial | Problema identificado | Acción propuesta |
|---|---|---|---|---|---|
| H01 | Code Smell · CRITICAL | `python:S3776` | `backend/app/records/version_content.py:4` | Validación de motivos con complejidad 16, sobre el límite de 15. | Reducir el anidamiento al normalizar los motivos de indisponibilidad. |
| H02 | Code Smell · CRITICAL | `python:S1192` | `backend/app/records/version_service.py:20` | El mensaje de versión inexistente se repite en tres negativas. | Centralizar el mensaje compartido por las tres negativas `NotFound`. |
| H03 | Code Smell · CRITICAL | `python:S3776` | `backend/app/traceability/service.py:34` | El alcance de historial concentra decisiones y alcanza complejidad 19. | Separar por tipo de objeto y validar autorización, concurrencia y proyección en un cambio posterior. |

## H01 · Normalización de contenido editable

Issue `c3ffd28b-cd8c-45c1-b03e-ad322346c93e`, abierto en línea base. SonarQube midió 16 de complejidad cognitiva con máximo 15. [Captura de SonarQube](evidencias/hallazgos/H01.png).

```python
if current.get(field) == "No disponible":
    if not current.get(reason):
        raise ValidationFailed(
            {reason: "Explique por qué el contenido no está disponible"}
        )
else:
    current.pop(reason, None)
```

`merge_content` combina la validación del voto con la normalización de motivos en dos campos. En el segundo bloque, la condición de error queda dentro de la condición de estado y de la iteración. Esto dificulta comprobar si la edición exige, conserva o elimina un motivo y aumenta el riesgo de persistir justificaciones obsoletas. La modificación propuesta elimina primero los motivos que dejan de aplicar y continúa con el siguiente campo. La validación del motivo obligatorio queda en el mismo nivel que la primera condición. El riesgo de regresión es alterar la precedencia de errores o el contenido persistido. Se comprueban ambas parejas campo/motivo, conservación, rechazo, limpieza y las validaciones existentes de voto.

## H02 · Respuesta uniforme al abrir o guardar una versión

Issue `38a34c48-b3f3-468e-87af-2473db97daaa`, abierto en línea base. SonarQube encontró tres usos de `"La versión no existe"` en el mismo módulo. [Captura de SonarQube](evidencias/hallazgos/H02.png).

```python
if actor is None or version is None:
    raise NotFound("La versión no existe")
# El mismo literal aparece al denegar por sensibilidad o por falta de
# una tarea activa para el rol Pregrado.
```

`_editable_version` repite por separado el texto de una respuesta deliberadamente uniforme. Una modificación futura podría desalinear el contrato HTTP 404 y hacer distinguibles casos que el servicio trata igual. Una constante privada representa ese mensaje en los tres caminos. Se preservan las condiciones, las excepciones, el orden de comprobación y el texto enviado al cliente. La regresión verifica las negativas por sensibilidad, falta de asignación y actor ausente, junto a las respuestas 403 y 409 y la ausencia de nuevas revisiones o eventos.

## H03 · Alcance de historial por objeto

Issue `86549278-104d-4cd7-a24d-a7e5d4e92442`, abierto en línea base. SonarQube midió 19 de complejidad cognitiva con máximo 15. [Captura de SonarQube](evidencias/hallazgos/H03.png).

```python
if kind in {"resolution", "resolution_version"}:
    resolution_id = (
        object_id if kind == "resolution"
        else repository.resolution_for_version(db, object_id)
    )
    # Luego se bloquea la fila, se verifica el acceso vigente
    # y se construye el alcance de eventos.
```

`_scope` combina detección del tipo, acceso al objeto, bloqueos y proyección de versiones. La densidad de decisiones eleva el riesgo de cambiar inadvertidamente la autorización vigente o la secuencia de bloqueos al extender el historial. Se propone separar el alcance de resoluciones en una función específica y conservar las verificaciones de los demás tipos. Para validar ese cambio, habría que ejecutar los casos de historial por rol, revocación, inexistencia, trazabilidad y concurrencia sobre PostgreSQL. Este hallazgo queda pendiente dentro del límite de dos correcciones.

## Verificación posterior

- **H01** quedó `CLOSED/FIXED` tras el commit `763c5c1`. La complejidad del archivo pasó de 16 a 14. [Captura del cierre](evidencias/posterior/hallazgos/H01.png) · [Diff](evidencias/correcciones/H01.diff) · [Prueba dirigida](evidencias/correcciones/H01-pruebas.log) · [Medida del archivo](evidencias/posterior/H01-complejidad.json)
- **H02** quedó `CLOSED/FIXED` tras el commit `06e9d2f` y el espaciado requerido por Ruff en `ec78633`. [Captura del cierre](evidencias/posterior/hallazgos/H02.png) · [Diff](evidencias/correcciones/H02.diff) · [Espaciado](evidencias/correcciones/H02-espaciado.diff) · [Prueba dirigida](evidencias/correcciones/H02-pruebas.log)
- **H03** sigue `OPEN`. La consulta por ID confirma los estados de los tres hallazgos. [API posterior](evidencias/posterior/verificacion_issues.json)
