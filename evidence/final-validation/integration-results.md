# Integración F11

11/12/2026 · `36a965bd440147876713c952db21df925fe08481` · Windows y PostgreSQL 17.12 en `127.0.0.1:55432`. `uv run --locked pytest tests/integration -q -rs` con [opciones de evidencia](commands.md): salida **0**, **72 aprobadas / 0 fallidas / 0 omitidas**, **35,53 s** de comando. [JUnit](junit-integration.xml).

La preparación inicial en un puerto alternativo fue rechazada por la guarda `isolated_target`; no se cambiaron las reglas de aislamiento. Con el puerto admitido, durante el arranque de Sonar hubo una pasada con tiempos de conexión agotados y una aserción con reloj de host diferente. El reintento dirigido aprobó antes de cambiar dependencias. La prueba de filtro ahora usa el instante persistido para verificar inclusividad con ambos límites iguales, sin depender del desfase Windows/WSL2.

La revisión intermedia `50be404` dio 70/0/0 con el nuevo adaptador. El candidato añade dos casos: alta ACADE con auditoría fechada y cambio Votación → Consenso persistente. Los demás cambios refuerzan aserciones en casos existentes. [Matriz CP/CT](../../docs/traceability/aceptacion-local-f11.md).
