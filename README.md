# Repositorio Digital DESIM — Prototipo Beta

Prototipo frontend estático del Repositorio Digital DESIM para consultar, registrar, actualizar, revisar y certificar fichas históricas de resoluciones del Consejo de Derechos Humanos.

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
- Biblioteca de resoluciones con búsqueda, filtros, ordenamiento y tarjetas de resultados.
- Consulta de ficha digital con datos constantes, estables y dinámicos.
- Registro y edición de fichas.
- Validaciones de formulario: título obligatorio y voto condicionado por tipo de adopción.
- Control de acceso RBAC simulado para demo: Director DIDEHU, Funcionario DESIM, Practicante ACADE y Practicante Pregrado.
- Bitácora de auditoría local para cambios y transiciones de estado.
- Flujo de revisión/certificación: enviar a revisión, certificar e inmovilizar, rechazar con observación.
- Bloqueo de edición para fichas certificadas.
- Comentarios, sesiones, tareas Kanban y estadísticas.

## Evidencia de requisitos

| Requisito | Evidencia en prototipo |
| --- | --- |
| RF-01 Consultar memoria histórica | Biblioteca, búsqueda, filtros, detalle de ficha, restricciones por sensibilidad para Pregrado. |
| RF-02 Registrar y actualizar ficha | Rutas `#registrar` y `#editar`, persistencia en `localStorage`, validación de título, voto condicionado y bitácora. |
| RF-03 Solicitar, revisar, certificar e inmovilizar | Botones de workflow por rol, confirmación de certificación, rechazo con motivo, estado `Certificada` y bloqueo de edición. |
| RNF Seguridad/trazabilidad | RBAC simulado, bitácora no editable desde la UI y fichas certificadas inmovilizadas. |
| RNF Portabilidad | HTML/CSS/JS plano compatible con navegadores modernos; assets locales en `assets/figma-beta/`. |
| RNF Mantenibilidad | Separación simple por archivo (`index.html`, `styles.css`, `app.js`) y constantes/helpers con nombres descriptivos. |

## Calidad y estructura

- `index.html`: entrypoint semántico y carga de estilos/scripts.
- `styles.css`: sistema visual, layout Figma Beta, responsive, estados y componentes.
- `app.js`: estado local, rutas hash, renderizado, handlers, RBAC simulado y workflow.
- `assets/figma-beta/`: assets locales y guía para reemplazar placeholders por exports oficiales de Figma.
- `docs/`: especificación DESIM usada como fuente de requisitos.

## Nota de alcance

Este es un **prototipo frontend**. RBAC, auditoría, certificación y persistencia están simulados en navegador mediante JavaScript y `localStorage`; en producción deberían respaldarse con backend, autenticación institucional, base de datos y auditoría inmutable.
