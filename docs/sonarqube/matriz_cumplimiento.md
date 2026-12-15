# Matriz de cumplimiento — Foro 07

La actividad se rige por «07 - Análisis del proyecto con SonarQube», publicado por Oscar Raúl Aguayo Benzan. La orden de trabajo añade trazabilidad, verificación y reproducción. El alcance de correcciones comprende tres hallazgos seleccionados y dos intervenidos cuando el análisis ofrece suficientes candidatos.

| ID | Actividad | Criterio de aceptación | Evidencia |
|---|---|---|---|
| CA01 | Configurar SonarQube | Servicio `UP`, imágenes fijadas y procedimiento reproducible | Guía y estado del servidor |
| CA02 | Preservar línea base | Dashboard, API, commit y tarea identificables | `evidencias/inicial/` |
| CA03 | Registrar métricas | Nueve métricas del foro y explicación de las ausentes | Comparación y JSON |
| CA04 | Seleccionar hallazgos | Tres issues reales o justificación verificable | Registro y exportación inicial |
| CA05 | Evaluar mantenibilidad | Incluir un Code Smell si se detecta alguno | Registro de hallazgos |
| CA06 | Aplicar mejoras | Dos correcciones si existen candidatos suficientes, trazables en código y API | Commits, pruebas e issues |
| CA07 | Repetir análisis | Mismo servidor, proyecto, scanner, perfil, gate, modo y metodología | `evidencias/posterior/` y configuración |
| CA08 | Ejecutar regresión | Suites existentes y verificaciones pertinentes con resultados reales | Logs y JUnit |
| CA09 | Comparar resultados | Valores rastreables a la API y diferencias en puntos porcentuales | Tabla y JSON |
| CA10 | Interpretar impacto | Responder las cinco preguntas con datos de ambas mediciones | Conclusiones del informe |
| CA11 | Preparar informe | PDF y Word con secciones completas, capturas legibles y paginación | Informe PDF, Word editable y fuente común |
| CA12 | Actualizar repositorio | Commits trazables y guía operativa. Publicación si el remoto la autoriza | Rama, guía y verificación remota |
| CA13 | Garantizar integridad | Sólo datos observados y archivos identificados por SHA-256 | Manifiesto y auditoría |
| CA14 | Auditar la entrega | Cada criterio evaluado con evidencia y pendientes explícitos | Auditoría final |
