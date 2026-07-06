# Checklist de demostración del prototipo

Este documento mapea el estado del repositorio contra la pauta de evaluación **“2. Demostración de prototipo (30 pts)”**.

## 1. Ejecución funcional — 10 pts

**Estado esperado:** el prototipo corre sin errores esenciales y muestra funcionalidades clave.

**Evidencia en el repo:**

- `index.html` carga `styles.css` y `app.js` directamente, sin build ni dependencias.
- `app.js` pasa verificación de sintaxis con:

  ```bash
  node --check app.js
  ```

- La demo puede ejecutarse con:

  ```bash
  py -m http.server 4173 --bind 127.0.0.1
  ```

- Funcionalidades clave visibles:
  - Login.
  - Biblioteca de resoluciones.
  - Búsqueda, filtros y ordenamiento.
  - Ficha de lectura.
  - Registro y edición.
  - Comentarios.
  - Sesiones y tareas.
  - Workflow de revisión/certificación.

## 2. Implementación de RF y RNF — 10 pts

### RF-01: Consultar memoria histórica de resoluciones

**Implementado en prototipo:**

- Biblioteca con listado de resoluciones.
- Búsqueda por texto.
- Filtros por categoría, posición y año.
- Ordenamiento por nombre, sensibilidad, año, sesión e ítem.
- Vista de ficha consolidada.
- Restricción visible de sensibilidad para rol Practicante Pregrado.

### RF-02: Registrar y actualizar ficha de resolución

**Implementado en prototipo:**

- Crear ficha desde `#registrar`.
- Editar ficha desde `#editar?id=...`.
- Persistencia local con `localStorage`.
- Validación de título obligatorio.
- Campo `Voto de Chile` condicionado por `Tipo de adopción = Votación`.
- Registro de auditoría con usuario/rol, fecha/hora, acción y transición.
- Bloqueo de edición cuando la ficha está certificada.

### RF-03: Solicitar, revisar, certificar e inmovilizar ficha

**Implementado en prototipo:**

- Envío a revisión para roles operativos.
- Certificación e inmovilización por Director DIDEHU.
- Rechazo con observación obligatoria.
- Bitácora de auditoría.
- Estado visual de ficha: borrador, en revisión, rechazada o certificada.
- Edición bloqueada para fichas certificadas.

### RNF: seguridad, trazabilidad, mantenibilidad y portabilidad

**Evidencia:**

- Seguridad/RBAC: roles simulados para demostrar permisos y restricciones.
- Trazabilidad: bitácora local visible por ficha.
- Inmovilización: bloqueo de edición de fichas certificadas.
- Portabilidad: frontend estático, sin instalación ni backend.
- Mantenibilidad: separación por archivos y helpers con nombres descriptivos.

## 3. Buenas prácticas de código y calidad — 10 pts

**Evidencia en el repo:**

- Nombres descriptivos: `renderBiblioteca`, `renderEditar`, `selectRecords`, `addAuditLog`, `updateRecordFromForm`.
- Constantes para opciones y configuración: `STORAGE_KEY`, `CATEGORY_OPTIONS`, `POSITION_OPTIONS`, `ROLES`, `FIGMA_ASSETS`.
- Helpers de seguridad básica UI: `escapeHtml` para evitar inyección directa en renderizado.
- Separación de responsabilidades:
  - `index.html`: estructura base.
  - `styles.css`: sistema visual y componentes.
  - `app.js`: estado, rutas, render y lógica de interacción.
- Comentarios de sección para ubicar RF-01, RF-02/RF-03, estado y auditoría.
- Assets locales documentados en `assets/figma-beta/README.md`.

## Limitaciones declaradas

- RBAC, auditoría y persistencia son simulados en frontend.
- No hay backend ni base de datos real.
- Los documentos PDF asociados no están implementados como carga real.
- Algunos controles de confirmación usan `confirm()`/`prompt()` nativos; son funcionales, pero podrían reemplazarse por modales visuales para máxima fidelidad.
