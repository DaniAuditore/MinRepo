# Siete observaciones y deuda residual

11/12/2026 · revisión funcional `36a965bd440147876713c952db21df925fe08481`.

| Observación | Estado inicial | Acción y resultado | Evidencia | Pendiente |
|---|---|---|---|---|
| Rama de entrega | `main` predeterminada, un commit; `feature/avance-02` 51 commits detrás de recuperación. | Rama F11 publicada; checkpoint funcional aprobado en CI. | [CI](https://github.com/DaniAuditore/MinRepo/actions/runs/48807491138) | Aprobar consolidación sin squash, cambio de rama predeterminada y etiqueta. |
| REFACTOR | `9b49c3a` existía fuera de la historia consolidada (`merge-base --is-ancestor`, salida 1). | Se corrige su atribución; ciclo de CU-18 con refactor real de la limpieza de claves. | `e645753` → `ab6e326` → `9db15d1` | Los commits originales quedan intactos. |
| Trazabilidad | 60,78 % líneas / 26,19 % ramas. | 86,54 % / 76,19 %; políticas y proyección con unitarias, SQL con PostgreSQL. | [Cobertura](coverage-comparison.md) | Incrementar evidencia de combinaciones de SQL y fechas sin mezclar suites. |
| Idempotencia | `useRef` perdía la identidad al desmontar. | `sessionStorage` conserva UUID por cuenta, tarea y operación; Edge y PostgreSQL confirmaron único avance tras recarga. | [Navegador](browser-results.md) | Una pestaña abierta; la nota se reingresa. No se garantiza recuperación entre pestañas o dispositivos, ni tras cerrarla. |
| ESLint | 9.39.5 EOL desde 06/08/2026. | 10.16.0 más `@eslint/js` 10.0.1; misma configuración y sin reducir severidades de reglas activas comprobadas. | `8614151`; [soporte oficial](https://eslint.org/version-support/) | `whatwg-encoding` transitivo sigue emitiendo su advertencia independiente. |
| TestClient | Starlette 1.10.0: `Using httpx with starlette.testclient is deprecated; install httpx2 instead.` | Sustitución de dependencia de desarrollo por httpx2 2.18.1; se conservó TestClient. Regresión con advertencia como error positiva. | `50be404`; [integración](integration-results.md) | Ninguna acción requerida para esa advertencia. |
| Metas internas | Backend y frontend sin todas las metas ampliadas. | Backend y trazabilidad cumplen; frontend líneas cumple. Gate conserva sus umbrales. | [Comparación](coverage-comparison.md) | Frontend ramas 78,95 % y Sonar nuevo 84,5 %. |

La aceptación sobre certificados, estadísticas y demás CU diferidos sigue pendiente. No se usó una configuración de cobertura distinta para compensar esa brecha.

**Actualización de lista de tareas:** después de suspender por desactivación, una lista ya abierta puede seguir mostrando el estado anterior hasta volver a cargarla. El detalle y el servidor aplican la suspensión al instante; no se observó un guardado posterior autorizado. Reproducir este desajuste de presentación como regresión focalizada si se retoma.
