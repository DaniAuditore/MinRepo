**Universidad de La Frontera**\
Pruebas de Software

# Evaluación y mejora de la calidad del código mediante SonarQube

**Proyecto MinRepo · PSMR**\
Foro 07

**Integrantes**\
Daniel Opazo, Nicolás Toledo, Martín Zuñiga, Esteban Massa y Joaquín Aravena.

14 de diciembre de 2026

## 1. Descripción del proyecto {#proyecto}

MinRepo contiene PSMR, una plataforma académica de memoria institucional para resoluciones del Consejo de Derechos Humanos. Incluye sesiones, clasificación y registro de resoluciones, edición versionada, asignación de tareas y trazabilidad. El navegador utiliza una interfaz React 19 con TypeScript y Vite. La API FastAPI se ejecuta en Python 3.12 y utiliza servicios de aplicación, reglas de dominio y persistencia síncrona con SQLAlchemy, psycopg y PostgreSQL 17. Alembic mantiene el esquema.

Se analizaron las fuentes `backend/app`, `backend/migrations` y `frontend/src`. Las pruebas en `backend/tests` y `frontend/tests` se indexaron por separado. Por la delimitación de directorios, las dependencias, binarios, documentación y evidencias quedaron fuera de las fuentes. Se incluyeron las migraciones mantenidas por el equipo porque se ejecutan al desplegar el sistema.

## 2. Configuración y metodología {#metodologia}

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

### 2.1. Resultados iniciales {#resultados-iniciales}

![Figura 1. Dashboard inicial de PSMR-FORO en SonarQube, vista Overall Code.](evidencias/inicial/dashboard.png){#fig-inicial width=176mm}

**Tabla 1. Métricas globales originales**

| Métrica | Inicial | Métrica | Inicial |
|---|---:|---|---:|
| Bugs | 0 | Maintainability Rating | A |
| Vulnerabilities | 0 | Security Rating | A |
| Code Smells | 141 | Reliability Rating | A |
| Coverage | 80,9 % | Quality Gate | OK |
| Duplications | 0,6 % | Security Hotspots | 0 |

Se detectaron 18 Code Smells críticos, 65 mayores y 58 menores. La deuda estimada fue 952 minutos. El rating de mantenibilidad A resume la proporción de deuda respecto del tamaño del código. El Quality Gate informó `OK` con una lista de condiciones evaluadas vacía.

Línea base [`98c071c`](https://github.com/DaniAuditore/MinRepo/commit/98c071c2ff4030bb8e150baecbad90acbc462377). Análisis `b7041854-4e3c-4136-9943-9da25f9857dd`, procesado el 14 de diciembre de 2026 a las 20:12:28 (UTC−03). Tarea CE `bf0d90a3-c0de-45e7-9d70-61a576a191b4`.

## 3. Hallazgos identificados {#hallazgos}

**Tabla 2. Selección por impacto y gravedad**

| ID | Tipo y gravedad | Regla SonarQube | Archivo y línea | Problema identificado | Acción propuesta |
|---|---|---|---|---|---|
| H01 | Code Smell · CRITICAL | `python:S3776` | version_content.py, L4 | Validación de motivos con complejidad 16, sobre el límite de 15. | Reducir el anidamiento de esa validación. |
| H02 | Code Smell · CRITICAL | `python:S1192` | version_service.py, L20 | El mensaje «La versión no existe» se repite en tres negativas. | Centralizar el mensaje en una constante. |
| H03 | Code Smell · CRITICAL | `python:S3776` | traceability/service.py, L34 | El alcance de historial concentra decisiones y alcanza complejidad 19. | Separar el alcance por tipo de objeto en un avance posterior. |

### H01. Complejidad al validar motivos de indisponibilidad

Issue `c3ffd28b-cd8c-45c1-b03e-ad322346c93e`. En `records/version_content.py`, `merge_content` reúne reglas de voto y validación anidada de motivos. El anidamiento aumenta el riesgo de conservar un motivo obsoleto, omitir un error obligatorio o alterar su precedencia. Se verificaron ambas parejas campo/motivo y la compatibilidad con las reglas de voto. Véanse [figura 4](#fig-h01-abierto) y [figura 5](#fig-h01-cerrado).

### H02. Texto duplicado en negativas de acceso

Issue `38a34c48-b3f3-468e-87af-2473db97daaa`. En `records/version_service.py`, `_editable_version` entrega la misma respuesta 404 ante inexistencia, visibilidad insuficiente o falta de tarea activa para Pregrado. Mantener tres mensajes separados facilita que diverjan. Se comprobó la excepción, el cuerpo compartido y la ausencia de escritura o eventos en las negativas. Véanse [figura 6](#fig-h02-abierto) y [figura 7](#fig-h02-cerrado).

### H03. Complejidad del alcance de historial

Issue `86549278-104d-4cd7-a24d-a7e5d4e92442`. `_scope` determina los objetos consultables, ordena los bloqueos y aplica controles de visibilidad según tipo y rol. Se propone aislar la rama de resolución y versión para facilitar la revisión de permisos, alcance de eventos y orden de consultas. La intervención futura requiere verificar acceso por rol, revocación y concurrencia sobre PostgreSQL. Se mantiene pendiente. Véase [figura 2](#fig-h03-abierto).

![Figura 2. H03 abierto en la línea base, regla python:S3776.](evidencias/hallazgos/H03.png){#fig-h03-abierto width=160mm}

## 4. Correcciones implementadas {#correcciones}

### 4.1. H01 · Simplificación del flujo de validación

Se reemplazó el anidamiento por un flujo que limpia los motivos que dejan de aplicar antes de validar los casos restantes. [Commit 763c5c1](https://github.com/DaniAuditore/MinRepo/commit/763c5c1c5a00aa16d944ade67b0e4a4299139a4b)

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

### 4.2. H02 · Una fuente para el mensaje de versión inexistente

Los tres `raise NotFound` reutilizan la constante. El tipo de excepción y las condiciones de acceso se preservaron. [Commit 06e9d2f](https://github.com/DaniAuditore/MinRepo/commit/06e9d2f9245102c06550d965281b7795f9f4b33b)

```python
# Antes, este literal se repetía en las tres negativas.
raise NotFound("La versión no existe")

# Después, se reutiliza el mismo mensaje en los tres puntos.
_VERSION_NOT_FOUND_MESSAGE = "La versión no existe"
raise NotFound(_VERSION_NOT_FOUND_MESSAGE)
```

### 4.3. Pruebas de caracterización y regresión {#pruebas}

Se añadieron dos casos unitarios de caracterización para H01 y se verificó el cuerpo 404 en las pruebas existentes de H02. Pasaron las 13 comprobaciones dirigidas sobre las fuentes originales y, tras las correcciones, las 6 de H01, las 7 de H02 y las suites de la tabla 3. [Commit 70a0d7f](https://github.com/DaniAuditore/MinRepo/commit/70a0d7fbee4ec9bde1e264cdced00a0a90a15816)

**Tabla 3. Resultado de las suites**

| Suite | Inicial | Posterior |
|---|---:|---:|
| Backend unitarias | 162 | 164 |
| Integración PostgreSQL | 78 | 78 |
| BDD | 34 | 34 |
| Frontend Vitest | 46 | 46 |
| **Total aprobado** | **320** | **322** |
| Fallidas u omitidas | 0 | 0 |

Ruff, ESLint, TypeScript y build aprobaron. La [sección 5.1](#interpretacion) distingue el aporte de las pruebas nuevas y el de los cambios en las fuentes.

## 5. Resultados posteriores {#resultados-posteriores}

![Figura 3. Dashboard posterior de PSMR-FORO en SonarQube, vista Overall Code.](evidencias/posterior/dashboard.png){#fig-posterior width=176mm}

**Tabla 4. Comparación de código global**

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

H01 y H02 quedaron `CLOSED/FIXED`. H03 permanece `OPEN`. El conjunto de IDs activos sólo cambió por esos dos cierres. El gate posterior evaluó cobertura nueva 100,0 %, duplicación nueva 0,0 % y cero issues nuevos. El análisis inicial registró `OK` sin condiciones efectivas. La configuración del gate fue la misma en ambas mediciones.

### 5.1. Interpretación de cobertura y duplicación {#interpretacion}

**Cobertura.** SonarQube combina líneas ejecutadas y condiciones cubiertas. El aumento de 80,9 % a 81,1 % equivale a 0,2 puntos porcentuales. Quedaron 505 líneas y 157 condiciones sin cubrir, frente a 507 y 160 inicialmente. Con el código original, los casos de caracterización cubrieron dos líneas y tres ramas adicionales de Python. Las fuentes corregidas añadieron dos líneas instrumentadas y cubiertas, y el LCOV de frontend fue idéntico.

**Duplicación.** El 0,6 % representa la proporción de líneas que forman parte de bloques duplicados identificados por SonarQube. Se mantuvo en ambas mediciones. Eliminar un literal repetido resolvió H02 según su regla, mientras que la detección de bloques duplicados opera sobre secuencias más amplias. [Definición de métricas de SonarQube](https://docs.sonarsource.com/sonarqube-community-build/user-guide/code-metrics/metrics-definition)

## 6. Conclusiones {#conclusiones}

1. **Estado general de calidad.** El análisis posterior registró ratings A/A/A, cobertura global de 81,1 % y duplicación de 0,6 %. Quedaron 139 Code Smells, 16 de ellos críticos. El Quality Gate incorporado evaluó los cambios recientes. La deuda global sigue disponible para priorización.
2. **Problemas más importantes.** Los dos hallazgos de complejidad afectan la comprensión de reglas de edición e historial. El mensaje duplicado de versión inexistente afecta una respuesta HTTP que debe mantenerse uniforme. Los tres fueron críticos según las reglas activas de SonarQube.
3. **Cambios aplicados.** Se aplanó la validación de motivos y se centralizó el texto de las tres negativas 404. La regresión aprobó las 322 pruebas de la [sección 4.3](#pruebas). El ajuste de espaciado de H02 exigido por Ruff quedó en el [commit ec78633](https://github.com/DaniAuditore/MinRepo/commit/ec7863311504f82af342fb79f34ce5d396e82f9a).
4. **Métricas que mejoraron.** Se resolvieron dos Code Smells, la deuda estimada bajó 12 minutos y la complejidad de H01 pasó de 16 a 14. La cobertura global aumentó 0,2 puntos porcentuales. La [sección 5.1](#interpretacion) detalla el aporte de las pruebas y de los cambios en el código.
5. **Trabajo pendiente.** Priorizar H03 por su relación con permisos y trazabilidad. Después, revisar las funciones complejas de sesiones y tareas y los mensajes de estado de la interfaz señalados por reglas de accesibilidad. Agrupar los avisos de pruebas y APIs deprecadas para tratarlos con regresiones específicas. Revisar las funciones vacías de migraciones históricas en su contexto.

El análisis estático cubre los lenguajes y reglas activados y la edición Community tiene detección limitada de inyecciones. El scanner registró que omitió el análisis de dependencias. Las pruebas dinámicas verifican los escenarios ejecutados. Los ceros registrados en Bugs, Vulnerabilities y Security Hotspots se interpretan dentro de ese alcance.

## 7. Reproducibilidad y repositorio {#reproducibilidad}

Revisión posterior [`ec78633`](https://github.com/DaniAuditore/MinRepo/commit/ec7863311504f82af342fb79f34ce5d396e82f9a). Análisis `7f5a2b38-30cd-43b1-bed5-9a09216c13c6`, procesado el 14 de diciembre de 2026 a las 20:21:24 (UTC−03). Tarea CE `91d9ad20-a51e-4376-b3a1-04d66210a1fe`.

Use los dos commits indicados. Instale dependencias desde los lockfiles, levante SonarQube y PostgreSQL de prueba con Compose y ejecute `scripts/pruebas-sonar.py` y `scripts/analizar-sonar.py` para cada revisión. La guía incluye la configuración del proyecto y la comprobación SHA-256 de las evidencias. [Repositorio MinRepo](https://github.com/DaniAuditore/MinRepo) · [Rama de trabajo](https://github.com/DaniAuditore/MinRepo/tree/feature/sonarqube-quality-analysis) · [Guía de reproducción](https://github.com/DaniAuditore/MinRepo/blob/feature/sonarqube-quality-analysis/docs/sonarqube/README.md)

**Referencias.** Oscar Raúl Aguayo Benzan, «07 - Análisis del proyecto con SonarQube», enunciado del foro. Gabriel Aillapán San Martín, «Guía Rápida para uso de SonarQube con Docker», material docente. Documentación de SonarSource. [Instalación con Docker](https://docs.sonarsource.com/sonarqube-community-build/server-installation/from-docker-image/set-up-and-start-container) · [Standard Experience](https://docs.sonarsource.com/sonarqube-community-build/instance-administration/analysis-functions/instance-mode/standard-experience) · [Definición de métricas](https://docs.sonarsource.com/sonarqube-community-build/user-guide/code-metrics/metrics-definition)

## Anexo. Evidencias de los hallazgos {#anexo}

Los recortes destacan la regla, el archivo y el estado en la interfaz. El repositorio conserva las capturas originales completas. Las figuras 5 y 7 se tomaron de los resultados existentes del análisis posterior.

### H01 · Validación de contenido editable

![Figura 4. H01 abierto en la línea base, regla python:S3776.](evidencias/hallazgos/H01.png){#fig-h01-abierto width=176mm}

![Figura 5. H01 en estado Closed (Fixed).](evidencias/posterior/hallazgos/H01.png){#fig-h01-cerrado width=176mm}

### H02 · Mensaje de versión inexistente

![Figura 6. H02 abierto en la línea base, regla python:S1192.](evidencias/hallazgos/H02.png){#fig-h02-abierto width=176mm}

![Figura 7. H02 en estado Closed (Fixed).](evidencias/posterior/hallazgos/H02.png){#fig-h02-cerrado width=176mm}
