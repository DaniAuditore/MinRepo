# Auditoría final del Foro 07

Un agente revisor independiente contrastó las mediciones, las capturas reales y los commits. El script `comparar-sonar.py` cotejó las revisiones con el historial de análisis, los IDs de Compute Engine, el proyecto, las versiones, el modo, el gate, los perfiles y el inventario de archivos. Se verificaron las dos resoluciones por ID. La revisión confirmó 133 archivos de inventario API (67 fuentes y 66 pruebas) con las mismas rutas. El scanner indexó 146 archivos; el inventario de componentes con lenguaje no representa todos los archivos preprocesados.

## Resultado por criterio

| ID | Estado | Verificación |
|---|---|---|
| CA01 | CUMPLE | El servicio devolvió `UP`; versiones fijadas en Compose, dashboard accesible y guía de reproducción. |
| CA02 | CUMPLE | Captura y exportaciones de `b7041854-4e3c-4136-9943-9da25f9857dd` vinculadas a `98c071c`. Compute Engine terminó antes del commit de preservación `02f69d4` y de las correcciones. |
| CA03 | CUMPLE | Las nueve métricas del foro están presentes para código global. El informe distingue métricas de código nuevo y Security Hotspots. |
| CA04 | CUMPLE | H01, H02 y H03 tienen ID, regla, gravedad, ubicación inicial, explicación y captura de SonarQube. |
| CA05 | CUMPLE | Los tres issues seleccionados son Code Smells de gravedad CRITICAL. |
| CA06 | CUMPLE | H01 y H02 figuran `CLOSED/FIXED` en la API y hay cambios revisables en dos archivos de producción. H03 sigue `OPEN`. |
| CA07 | CUMPLE | Segundo análisis `7f5a2b38-30cd-43b1-bed5-9a09216c13c6` en el mismo proyecto y servidor, con mismo scanner, perfiles, gate, modo e inventario de archivos. El diagnóstico core está separado como antecedente. |
| CA08 | CUMPLE | 320 pruebas iniciales y 322 posteriores aprobadas, sin fallos ni omisiones. Backend unitario, PostgreSQL/integración, BDD y frontend separados. |
| CA09 | CUMPLE | La tabla coincide con la API; se verificaron dos resoluciones y cero issues activos adicionales. Cobertura y duplicación se expresan en puntos porcentuales. |
| CA10 | CUMPLE | La sección 6 del informe responde las cinco preguntas con referencia a métricas, pruebas y pendientes. |
| CA11 | CUMPLE | PDF y Word A4 generados desde `informe.md`, con nueve páginas numeradas en el render verificado, siete capturas reales y enlaces inspeccionados. El DOCX contiene tablas y código editables. |
| CA12 | CUMPLE | Commits Conventional Commits con evidencias y rama de trabajo disponible en origin. La guía reproduce ambos escaneos con un clon completo para mantener la información SCM. |
| CA13 | CUMPLE | Los IDs y las cifras provienen de análisis reales. Manifiesto SHA-256 cotejado contra las evidencias y ambos informes. La revisión de publicación sólo incluye archivos de la actividad. |
| CA14 | CUMPLE | Auditoría independiente y verificación de la entrega registradas en este documento. |

## Defectos encontrados y resueltos

| Gravedad | Observación y consecuencia | Corrección y comprobación |
|---|---|---|
| Media | Al introducir la constante de H02, Ruff informó `I001` por una línea en blanco. El comando de regresión rechazó iniciar el análisis posterior. | Se ajustó el espaciado en `ec78633`, se repitieron todas las suites y Ruff aprobó. [Registro inicial](evidencias/correcciones/H02-formato-previo.log) · [Verificación](evidencias/posterior/ruff-check.log) |
| Media | El ejemplo inicial de worktree dejaba los datos administrativos de Git fuera del volumen de Docker y podía impedir el acceso SCM al reproducir. | La guía usa un clon completo y el scanner distingue el SHA analizado. [Guía](README.md) |
| Media | La consulta API de código nuevo sin rama devolvía `PREVIOUS_VERSION`, dato insuficiente para interpretar el Quality Gate evaluado. | La consulta con `branch=main` confirmó `NUMBER_OF_DAYS=30`, con fecha de configuración 20:10:58, anterior a las dos mediciones. El informe distingue la primera respuesta `OK` sin condiciones de las tres condiciones evaluadas después. [API de rama](evidencias/posterior/periodo_rama_main.json) |
| Baja | El primer PDF separó la referencia del análisis posterior en una página casi vacía. | Se ubicaron las referencias verificables en la sección de reproducibilidad y se inspeccionaron las páginas regeneradas. [PDF](Informe_SonarQube_MinRepo.pdf) |

La comparación del diff no mostró modificaciones de `compose.yaml`, `sonar-project.properties` ni los workflows. Las dos correcciones actúan sobre el código, sin exclusiones ni supresiones en los archivos cambiados. El escáner registró un aviso de TextAndSecrets para archivos sin lenguaje asociado y omitió el análisis de dependencias. Esas limitaciones se conservaron en los logs y en la interpretación de los resultados. Los casos sintéticos se ejecutaron sobre PostgreSQL de pruebas aislado y el repositorio no contiene credenciales de esa instancia.

## Revisión documental de cierre

- **Portada.** Se usó la nómina del informe de Avance 02 y se contrastaron las grafías con el traspaso F02/F03 y el registro de personal DESIM. La portada consigna Daniel Opazo, Nicolás Toledo, Martín Zuñiga, Esteban Massa y Joaquín Aravena. Se conservó la grafía «Zuñiga» del registro del equipo. [Informe de Avance 02](../delivery/avance-02-informe.md) · [Traspaso F02/F03](../planning/handoff-f02-f03.md) · [Personal involucrado](../Sistema_de_Gestion_de_Memoria_Institucional_DESIM_V3.md#13-personal-involucrado)
- **Tabla, pruebas y referencias.** Se verificaron las reglas en una sola línea, la columna de problema identificado, la correspondencia entre figuras y secciones, y los recuentos de pruebas contra los JUnit conservados. Los porcentajes y estados se contrastaron con la comparación y la API archivada. [Comparación](comparacion_metricas.md) · [Fuente común](informe.md)
- **Capturas de cierre.** La interfaz de SonarQube mostraba H01 y H02 como `Closed (Fixed)` en los resultados ya procesados. Las figuras se recortaron para destacar el detalle. El Word conserva los PNG completos en su paquete y el manifiesto identifica los originales. [H01](evidencias/posterior/hallazgos/H01.png) · [H02](evidencias/posterior/hallazgos/H02.png) · [Procedencia](evidencias/posterior/hallazgos/capturas.json)
- **Composición.** Pandoc 3.9 y python-docx 1.2.0 generaron el DOCX con cinco tablas nativas, estilos de Word, idioma `es-CL`, márgenes A4 y campos de número de página. LibreOffice 26.8.3.1 renderizó el Word y exportó su composición a PDF. Una segunda renderización del DOCX coincidió página a página con el PDF. La inspección visual comprobó las nueve páginas, las tablas, las figuras, la numeración y los destinos de enlace. [PDF](Informe_SonarQube_MinRepo.pdf) · [Word](Informe_SonarQube_MinRepo.docx)
- **Integridad.** Se verificaron 109 entradas SHA-256. Las 104 evidencias originales coinciden byte a byte con el manifiesto anterior. Se añadieron ambos informes, las dos capturas y su registro de procedencia. [Manifiesto](evidencias/manifiesto.json)
- **Publicación.** GitHub respondió HTTP 200 para el repositorio, la rama, la guía y los cinco commits citados en el informe. Se verificó la referencia remota de la misma rama. [Repositorio](https://github.com/DaniAuditore/MinRepo) · [Rama](https://github.com/DaniAuditore/MinRepo/tree/feature/sonarqube-quality-analysis)

## Propuesta de integración

**Título** · Evaluación de calidad de MinRepo con SonarQube para el Foro 07

La rama incorpora dos análisis comparables de MinRepo y su documentación. H01 simplifica la validación de motivos de indisponibilidad. H02 unifica el mensaje 404 de versión. H03 queda pendiente. El segundo análisis registró 139 Code Smells frente a 141 y 81,1 % de cobertura frente a 80,9 %. Pasaron 322 pruebas, Ruff, ESLint, TypeScript y build.

Rama base `main`. Rama propuesta `feature/sonarqube-quality-analysis`. La propuesta queda preparada para revisión en GitHub. [Comparar ramas](https://github.com/DaniAuditore/MinRepo/compare/main...feature/sonarqube-quality-analysis?expand=1)
