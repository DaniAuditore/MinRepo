<div class="portada" markdown="1">

**Universidad de La Frontera**<br>
Pruebas de Software

# Evaluación y mejora de la calidad del código mediante SonarQube

**Proyecto MinRepo · PSMR**<br>
Foro 07

**Equipo del proyecto consignado en el SRS 1.2**<br>
Daniel Opazo, Nicolas Toledo, Martin Zuñiga, Esteban Massa y Joaquin Aravena.

14 de diciembre de 2026

</div>

<div class="salto"></div>

## 1. Descripción del proyecto

MinRepo contiene PSMR, una plataforma académica de memoria institucional para resoluciones del Consejo de Derechos Humanos. Incluye sesiones, clasificación y registro de resoluciones, edición versionada, asignación de tareas y trazabilidad. El navegador utiliza una interfaz React 19 con TypeScript y Vite. La API FastAPI se ejecuta en Python 3.12 y utiliza servicios de aplicación, reglas de dominio y persistencia síncrona con SQLAlchemy, psycopg y PostgreSQL 17. Alembic mantiene el esquema.

Se analizaron las fuentes `backend/app`, `backend/migrations` y `frontend/src`. Las pruebas en `backend/tests` y `frontend/tests` se indexaron por separado. Por la delimitación de directorios, las dependencias, binarios, documentación y evidencias quedaron fuera de las fuentes. Se incluyeron las migraciones mantenidas por el equipo porque se ejecutan al desplegar el sistema.

## 2. Configuración y metodología

| Elemento | Configuración de ambas mediciones |
|---|---|
| Entorno | Windows y Docker Desktop con contenedores Linux. PostgreSQL 17.12 independiente para SonarQube y una base efímera separada para pruebas. |
| SonarQube | Community Build 26.12.0.136340, Standard Experience. Proyecto privado `PSMR-FORO`, rama de análisis `main`. |
| Scanner | SonarScanner CLI 8.5.0.16571, ejecutado con la imagen fijada por digest en Compose. |
| Perfiles | Sonar way comprehensive para Python, TypeScript y CSS. La API informa 409, 440 y 49 reglas activas, respectivamente. |
| Quality Gate | Sonar way incorporado, con 30 días para código nuevo en la rama `main` y versión de proyecto 0.1.0. |
| Pruebas y cobertura | Pytest unitario con Coverage.py (Cobertura XML). Vitest con V8 (LCOV). Integración y BDD basadas en PostgreSQL real, con resultados JUnit separados. |

Una corrida diagnóstica previa con el perfil predeterminado Sonar way core, en el proyecto `PSMR`, procesó la revisión original y devolvió cero issues activos. Se preservó como antecedente. Para el foro se creó `PSMR-FORO` con los perfiles oficiales comprehensive, que incorporan reglas adicionales de mantenibilidad. La comparación utiliza exclusivamente los dos análisis de ese proyecto, con perfil, modo, gate y alcance constantes.

Los logs confirman que el scanner leyó ambos informes de cobertura y que Compute Engine procesó las dos mediciones. Se normalizaron los separadores de ruta de LCOV al ejecutar Vitest en Windows. La cobertura de SonarQube usa el alcance completo de fuentes, mientras que la cobertura de terminal de Python corresponde a las pruebas unitarias de la aplicación. Las migraciones se ejercitaron contra PostgreSQL en integración.

<div class="salto"></div>

### 2.1. Resultados iniciales

<figure>
<img src="evidencias/inicial/dashboard.png" alt="Vista Overall Code de MinRepo antes de la intervención">
<figcaption>Figura 1. Dashboard inicial del proyecto PSMR-FORO en SonarQube, vista Overall Code.</figcaption>
</figure>

**Tabla 1. Métricas globales originales**

| Bugs | Vulnerabilities | Code Smells | Coverage | Duplications |
|---:|---:|---:|---:|---:|
| 0 | 0 | 141 | 80,9 % | 0,6 % |

| Maintainability Rating | Security Rating | Reliability Rating | Quality Gate |
|---:|---:|---:|---:|
| A | A | A | OK |

Se detectaron 18 Code Smells críticos, 65 mayores y 58 menores. La deuda estimada fue 952 minutos. El rating A de mantenibilidad proviene de la proporción de deuda calculada sobre el tamaño del código. Puede coexistir con issues críticos en funciones concretas. El scanner registró cero Security Hotspots. El gate informó `OK` con una lista de condiciones evaluadas vacía.

Línea base `98c071c2ff4030bb8e150baecbad90acbc462377`. Análisis `b7041854-4e3c-4136-9943-9da25f9857dd`, procesado el 14 de diciembre de 2026 a las 20:12:28 (UTC−03). Tarea CE `bf0d90a3-c0de-45e7-9d70-61a576a191b4`.

<div class="salto"></div>

## 3. Hallazgos identificados

**Tabla 2. Selección por impacto y gravedad**

<div class="tabla-hallazgos" markdown="1">

| ID | Regla | Componente y línea | Tipo y gravedad | Acción |
|---|---|---|---|---|
| H01 | `python:S3776` | `records/version_content.py:4` | Code Smell · CRITICAL | Reducir anidamiento en la validación de motivos. |
| H02 | `python:S1192` | `records/version_service.py:20` | Code Smell · CRITICAL | Centralizar el mensaje repetido de versión inexistente. |
| H03 | `python:S3776` | `traceability/service.py:34` | Code Smell · CRITICAL | Separar la resolución de alcance por tipo de objeto en un avance posterior. |

</div>

### H01. Complejidad al validar motivos de indisponibilidad

Issue `c3ffd28b-cd8c-45c1-b03e-ad322346c93e`. En `merge_content`, las reglas de voto conviven con la validación anidada de motivos dentro de una iteración. SonarQube registró complejidad cognitiva 16 frente al límite 15. El anidamiento expone al equipo a cambios que conserven motivos obsoletos, omitan un error obligatorio o alteren su precedencia. Se verificaron las dos parejas campo/motivo y la compatibilidad con respuestas de voto. Véase figura 3.

### H02. Texto duplicado en negativas de acceso

Issue `38a34c48-b3f3-468e-87af-2473db97daaa`. `_editable_version` repite tres veces el mensaje «La versión no existe». Los caminos de inexistencia, visibilidad insuficiente y falta de tarea activa para Pregrado comparten deliberadamente la respuesta 404. Mantener tres mensajes separados facilita que diverjan. Una constante privada conserva el mismo cuerpo de respuesta en los tres caminos. Se comprobó el tipo de excepción, el mensaje y la ausencia de escritura y eventos de auditoría en las negativas. Véase figura 4.

### H03. Complejidad del alcance de historial

Issue `86549278-104d-4cd7-a24d-a7e5d4e92442`. `_scope` alcanza 19 frente al límite 15. Determina los objetos consultables, ordena los bloqueos y aplica controles de visibilidad según tipo y rol. Se propone aislar la rama de resolución y versión, conservando la secuencia de consultas y bloqueos. Su riesgo está en omitir una condición de acceso o modificar el alcance de eventos. La intervención futura requiere probar acceso por rol, revocación y concurrencia sobre PostgreSQL. Se mantiene pendiente. Véase figura 5.

<div class="salto"></div>

## 4. Correcciones implementadas

### H01. Simplificación del flujo de validación

Commit [763c5c1](https://github.com/DaniAuditore/MinRepo/commit/763c5c1). Se reemplazó el anidamiento por un flujo que limpia los motivos que dejan de aplicar antes de validar los casos restantes.

**Antes**

```python
if current.get(field) == "No disponible":
    if not current.get(reason):
        raise ValidationFailed(
            {reason: "Explique por qué el contenido no está disponible"}
        )
else:
    current.pop(reason, None)
```

**Después**

```python
if current.get(field) != "No disponible":
    current.pop(reason, None)
    continue
if not current.get(reason):
    raise ValidationFailed(
        {reason: "Explique por qué el contenido no está disponible"}
    )
```

### H02. Una fuente para el mensaje de versión inexistente

Commit [06e9d2f](https://github.com/DaniAuditore/MinRepo/commit/06e9d2f). Los tres `raise NotFound` reutilizan la constante. El tipo de excepción y las condiciones de acceso se preservaron.

```python
# Antes, este literal se repetía en las tres negativas.
raise NotFound("La versión no existe")

# Después, se reutiliza el mismo mensaje en los tres puntos.
_VERSION_NOT_FOUND_MESSAGE = "La versión no existe"
raise NotFound(_VERSION_NOT_FOUND_MESSAGE)
```

El commit [70a0d7f](https://github.com/DaniAuditore/MinRepo/commit/70a0d7f) añadió dos casos unitarios de caracterización para H01 y verificó el cuerpo 404 en las pruebas existentes de H02. Las 13 comprobaciones dirigidas pasaron en las fuentes originales. Tras las correcciones pasaron las 6 pruebas dirigidas de H01 y las 7 de H02, además de la regresión completa. La sección siguiente separa el efecto de las pruebas añadidas del cambio en las fuentes.

<div class="salto"></div>

## 5. Resultados posteriores

<figure>
<img src="evidencias/posterior/dashboard.png" alt="Vista Overall Code de MinRepo tras corregir H01 y H02">
<figcaption>Figura 2. Dashboard posterior del mismo proyecto y modo en SonarQube.</figcaption>
</figure>

**Tabla 3. Comparación de código global**

| Métrica | Inicial | Posterior | Variación |
|---|---:|---:|---:|
| Bugs | 0 | 0 | 0 |
| Vulnerabilities | 0 | 0 | 0 |
| Code Smells | 141 | 139 | −2 |
| Coverage | 80,9 % | 81,1 % | +0,2 pp |
| Duplications | 0,6 % | 0,6 % | 0 pp |
| Maintainability Rating | A | A | Sin cambio |
| Security Rating | A | A | Sin cambio |
| Reliability Rating | A | A | Sin cambio |
| Quality Gate | OK | OK | Sin cambio de estado |
| Security Hotspots | 0 | 0 | 0 |
| Deuda técnica estimada | 952 min | 940 min | −12 min |
| Complejidad cognitiva | 562 | 560 | −2 |

H01 y H02 quedaron `CLOSED/FIXED`. H03 permanece `OPEN`. Los IDs activos sólo cambiaron por esos dos cierres. El gate posterior evaluó cobertura nueva 100,0 %, duplicación nueva 0,0 % y cero issues nuevos. El análisis inicial registró `OK` sin condiciones efectivas. La configuración del gate fue la misma en ambas mediciones.

<div class="salto"></div>

## 6. Conclusiones

1. **Estado general de calidad.** El análisis posterior registró ratings A/A/A, cobertura global de 81,1 % y duplicación de 0,6 %. Quedaron 139 Code Smells, 16 de ellos críticos. El Quality Gate incorporado evaluó los cambios recientes. La deuda global sigue disponible para priorización.
2. **Problemas más importantes.** Los dos hallazgos de complejidad afectan la comprensión de reglas de edición e historial. El mensaje duplicado de versión inexistente afecta una respuesta HTTP que debe mantenerse uniforme. Los tres fueron críticos según las reglas activas de SonarQube.
3. **Cambios aplicados.** Se aplanó la validación de motivos y se centralizó el texto de las tres negativas 404. La regresión verificó 164 unitarias Python, 78 de integración, 34 BDD y 46 frontend, con cero fallos y omisiones. Ruff, ESLint, tipado y build pasaron. Una corrección de espaciado de H02 exigida por Ruff quedó en el commit [ec78633](https://github.com/DaniAuditore/MinRepo/commit/ec78633).
4. **Métricas que mejoraron.** Se resolvieron dos Code Smells, la deuda estimada bajó 12 minutos y la complejidad de H01 pasó de 16 a 14. El aumento de cobertura global de 0,2 puntos porcentuales refleja ambos cambios de fuente y pruebas. Con el código original, la caracterización cubrió dos líneas y tres ramas adicionales de Python. El cambio de fuentes añadió dos líneas instrumentadas y cubiertas. Las ramas de Python no cambiaron por ese ajuste y el LCOV del frontend fue idéntico.
5. **Trabajo pendiente.** Priorizar H03 por su relación con permisos y trazabilidad. Después, revisar las funciones complejas de sesiones y tareas y los mensajes de estado de la interfaz señalados por reglas de accesibilidad. Agrupar los avisos de pruebas y APIs deprecadas para tratarlos con regresiones específicas. Revisar las funciones vacías de migraciones históricas en su contexto.

El análisis estático cubre los lenguajes y reglas activados y la edición Community tiene detección limitada de inyecciones. El scanner registró que omitió el análisis de dependencias. Las pruebas dinámicas verifican los escenarios ejecutados. Los ceros registrados en Bugs, Vulnerabilities y Security Hotspots se interpretan dentro de ese alcance.

## 7. Reproducibilidad y repositorio

Revisión posterior `ec7863311504f82af342fb79f34ce5d396e82f9a`. Análisis `7f5a2b38-30cd-43b1-bed5-9a09216c13c6`, procesado el 14 de diciembre de 2026 a las 20:21:24 (UTC−03). Tarea CE `91d9ad20-a51e-4376-b3a1-04d66210a1fe`.

Use los dos commits indicados. Instale dependencias desde los lockfiles, levante SonarQube y PostgreSQL de prueba con Compose y ejecute `scripts/pruebas-sonar.py` y `scripts/analizar-sonar.py` para cada revisión. La guía incluye la configuración del proyecto y la comprobación SHA-256 de las evidencias. [Rama de trabajo](https://github.com/DaniAuditore/MinRepo/tree/feature/sonarqube-quality-analysis) · [Guía de reproducción](https://github.com/DaniAuditore/MinRepo/blob/feature/sonarqube-quality-analysis/docs/sonarqube/README.md)

**Referencias.** Oscar Raúl Aguayo Benzan, «07 - Análisis del proyecto con SonarQube», enunciado del foro. Gabriel Aillapán San Martín, «Guía Rápida para uso de SonarQube con Docker», material docente. Documentación de SonarSource. [Instalación con Docker](https://docs.sonarsource.com/sonarqube-community-build/server-installation/from-docker-image/set-up-and-start-container) · [Standard Experience](https://docs.sonarsource.com/sonarqube-community-build/instance-administration/analysis-functions/instance-mode/standard-experience) · [Definición de métricas](https://docs.sonarsource.com/sonarqube-community-build/user-guide/code-metrics/metrics-definition)

<div class="salto"></div>

## Anexo. Evidencias de los hallazgos

<figure>
<img src="evidencias/hallazgos/H01.png" alt="Issue inicial H01 abierto en SonarQube">
<figcaption>Figura 3. H01, regla python:S3776 en la validación de contenido editable.</figcaption>
</figure>

<figure>
<img src="evidencias/hallazgos/H02.png" alt="Issue inicial H02 abierto en SonarQube">
<figcaption>Figura 4. H02, regla python:S1192 en la edición de versiones.</figcaption>
</figure>

<div class="salto"></div>

### Evidencia del hallazgo pendiente

<figure>
<img src="evidencias/hallazgos/H03.png" alt="Issue inicial H03 abierto en SonarQube">
<figcaption>Figura 5. H03, regla python:S3776 en la consulta de historial por objeto.</figcaption>
</figure>
