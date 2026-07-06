# Repositorio Digital DESIM — Prototipo Beta

Prototipo frontend estático del Repositorio Digital DESIM para consultar, registrar, actualizar, revisar y certificar fichas históricas de resoluciones del Consejo de Derechos Humanos, alineado con el contexto Aliante de fortalecimiento de la postura internacional de Chile en derechos humanos.

El proyecto está implementado con **HTML, CSS y JavaScript plano**, sin frameworks, sin dependencias y sin paso de build.

## Cómo ejecutar

Opción directa:

```text
Abrir index.html en un navegador moderno.
```

Opción recomendada para demo local:

```bash
py -m http.server 4173 --bind 127.0.0.1
```

Luego abrir:

```text
http://127.0.0.1:4173/index.html
```

## Funcionalidades clave demostrables

- Login visual según Figma Beta.
- Biblioteca de resoluciones con búsqueda predictiva, filtros, ordenamiento y tarjetas de resultados.
- Consulta de ficha digital con datos constantes, estables y dinámicos.
- Registro y edición de fichas.
- Validaciones de formulario: título obligatorio y voto condicionado por tipo de adopción.
- Control de acceso RBAC simulado para demo: Director DIDEHU, Funcionario DESIM, Practicante ACADE y Practicante Pregrado.
- Bitácora de auditoría local para cambios y transiciones de estado.
- Flujo de revisión/certificación: enviar a revisión, certificar e inmovilizar, rechazar con observación.
- Bloqueo de edición para fichas certificadas.
- Comentarios, sesiones con agregados locales por ítem/posición, tareas Kanban y estadísticas conceptuales.

## Evidencia de requisitos

| Requisito | Estado en prototipo | Evidencia honesta |
| --- | --- | --- |
| RF-01 Consultar memoria histórica | Demostrado | Biblioteca, búsqueda predictiva, filtros, detalle de ficha, sesiones vinculadas y restricciones por sensibilidad para Pregrado. |
| RF-02 Registrar y actualizar ficha | Demostrado como flujo frontend | Rutas `#registrar` y `#editar`, persistencia en `localStorage`, validación de título, voto condicionado y bitácora local. |
| RF-03 Solicitar, revisar, certificar e inmovilizar | Demostrado como flujo frontend | Acciones por rol, confirmación de certificación, rechazo con motivo, estado `Certificada` y bloqueo de edición. |
| RBAC y trazabilidad | Parcial / simulado | Roles, permisos y auditoría se ejercitan en la UI; no constituyen seguridad ni auditoría inmutable de producción. |
| Estadísticas y agregados | Parcial / conceptual | Conteos locales por sesión, tareas y favoritos; no hay backend analítico ni reportabilidad institucional. |
| Portabilidad y mantenibilidad | Demostrado | HTML/CSS/JS plano compatible con navegadores modernos; assets locales y separación simple por archivo. |
| Disponibilidad, HTTPS, RTO/RPO y respaldos | No demostrable sin infraestructura | Requieren despliegue, backend, operación, monitoreo y políticas institucionales fuera del alcance estático. |

## Calidad y estructura

- `index.html`: entrypoint semántico y carga de estilos/scripts.
- `styles.css`: sistema visual, layout Figma Beta, responsive, estados y componentes.
- `app.js`: estado local, rutas hash, renderizado, handlers, RBAC simulado y workflow.
- `assets/figma-beta/`: assets locales y guía para reemplazar placeholders por exports oficiales de Figma.
- `docs/`: especificación DESIM usada como fuente de requisitos.

## Nota de alcance

Este es un **prototipo frontend**. RBAC, auditoría, certificación, persistencia, estadísticas y agregados están simulados en navegador mediante JavaScript y `localStorage`; en producción deberían respaldarse con backend, autenticación institucional, base de datos, auditoría inmutable, HTTPS, respaldo/recuperación y una capa analítica real. Las estadísticas visibles son locales/conceptuales y no representan un backend completo de analítica institucional.
