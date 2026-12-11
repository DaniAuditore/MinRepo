# Checklist de demostración del prototipo

Este documento mapea el estado del repositorio contra la pauta de evaluación **“2. Demostración de prototipo (30 pts)”** y explicita su alineación con el contexto Aliante para postura internacional de Chile en derechos humanos.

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
  - Búsqueda predictiva, filtros y ordenamiento.
  - Ficha de lectura.
  - Registro y edición.
  - Comentarios.
  - Sesiones con agregados locales y tareas.
  - Workflow de revisión/certificación.

## 2. Implementación de RF y RNF — 10 pts

### Clasificación honesta de demostración

| Requisito | Estado | Evidencia observable | Límite del prototipo |
| --- | --- | --- | --- |
| RF-01 Consultar memoria histórica | Demostrado | Biblioteca, búsqueda predictiva, filtros por categoría/posición/año, ordenamiento, ficha y sesiones asociadas. | Datos precargados/locales, sin índice ni repositorio documental real. |
| RF-02 Registrar y actualizar ficha | Demostrado como frontend | Registro, edición, validaciones, `localStorage`, bitácora y campos DESIM/Aliante. | No hay base de datos, validación servidor ni control transaccional. |
| RF-03 Solicitar, revisar, certificar e inmovilizar | Demostrado como frontend | Envío a revisión, certificación, rechazo con motivo, estados e inmovilización visual/funcional. | No hay firma, autenticación institucional ni workflow backend. |
| RNF seguridad/RBAC | Parcial / simulado | Selector de rol en el drawer, restricciones para Pregrado/ACADE/Funcionario/Director. | No reemplaza autenticación, autorización ni segregación real de permisos. |
| RNF trazabilidad/auditoría | Parcial / simulado | Bitácora local por ficha con usuario, rol, acción y transición. | No es inmutable ni verificable fuera del navegador. |
| RNF rendimiento/usabilidad | Parcial | Flujos consultables en pocos pasos dentro del prototipo y búsqueda instantánea sobre datos locales. | No mide SLA real, tiempos <=120s/<=60s ni carga institucional. |
| RNF portabilidad/mantenibilidad | Demostrado | HTML/CSS/JS plano, sin dependencias ni build, assets locales. | No cubre operación productiva ni compatibilidad institucional certificada. |
| Disponibilidad, HTTPS, RTO/RPO, respaldos | No demostrable | — | Requieren infraestructura, despliegue, monitoreo, certificados y políticas de recuperación. |

### RF-01: Consultar memoria histórica de resoluciones

**Implementado en prototipo:**

- Biblioteca con listado de resoluciones.
- Búsqueda por texto con sugerencias predictivas desde título, ítem, grupo, año, sesión, sensibilidad, posición y categorías.
- Filtros por categoría, posición de Chile alineada a vocabulario Aliante y año.
- Ordenamiento por nombre, sensibilidad, año, sesión e ítem.
- Vista de ficha consolidada.
- Restricción visible de sensibilidad para rol Practicante Pregrado y edición restringida de sensibilidad Alta para Practicante ACADE.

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

- Seguridad/RBAC: roles simulados para demostrar permisos y restricciones; no es seguridad real de backend.
- Trazabilidad: bitácora local visible por ficha.
- Inmovilización: bloqueo de edición de fichas certificadas.
- Portabilidad: frontend estático, sin instalación ni backend.
- Estadísticas y agregados: conteos locales/conceptuales derivados de los datos del prototipo; no hay backend analítico ni reportabilidad institucional completa.
- Mantenibilidad: separación por archivos y helpers con nombres descriptivos.

## Guion natural de smoke demo

1. Abrir `index.html` o servir el proyecto con `py -m http.server 4173 --bind 127.0.0.1` e ingresar desde el login visual.
2. En Biblioteca, buscar por una sesión, ítem o categoría; seleccionar una sugerencia y abrir la ficha resultante.
3. Filtrar por “Posición de Chile” usando vocabulario Aliante (`Core Group`, `Copatrocinio`, `Apoyo simple`, `En Contra`, `Abstención`).
4. Crear o editar una ficha permitida; validar que el título sea obligatorio y que `Voto de Chile` sólo se habilite con `Tipo de adopción = Votación`.
5. Cambiar rol desde el drawer y verificar restricciones: Pregrado consulta sólo baja sensibilidad, ACADE no edita alta sensibilidad, Funcionario envía a revisión y Director certifica/rechaza.
6. Enviar una ficha a revisión, certificarla o rechazarla; revisar que la bitácora y el estado de ficha reflejen la transición.
7. Abrir Sesiones y Estadísticas locales para revisar agregados conceptuales por sesión sin presentarlos como analítica backend.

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

- RBAC, auditoría, persistencia, estadísticas y agregados son simulados en frontend.
- No hay backend ni base de datos real.
- No hay edición completa de sesiones/calendario ni gestión institucional real de analítica.
- Los documentos PDF asociados no están implementados como carga real.
- Algunos controles de confirmación usan `confirm()`/`prompt()` nativos; son funcionales, pero podrían reemplazarse por modales visuales para máxima fidelidad.
