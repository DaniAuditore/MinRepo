# language: es
@CU16
Característica: Gestionar sesiones del Consejo de Derechos Humanos
  Dirección y funcionarios registran sesiones identificables por tipo, número y año.
  Las fechas futuras pueden quedar Por confirmar; nunca se inventa una fecha real.

  @CP16_01
  Escenario: Registrar una sesión extraordinaria futura con fechas Por confirmar
    Dado que F1 es un funcionario activo
    Cuando F1 registra la sesión extraordinaria 01 del año 2026 con tema "Ensayo" y fechas Por confirmar
    Entonces la sesión queda registrada
    Y el calendario de 2026 muestra la sesión con fechas Por confirmar y sin fecha real

  @CP16_02
  Escenario: Rechazar un rango de fechas cuyo término precede al inicio
    Dado que F1 es un funcionario activo
    Cuando F1 registra la sesión ordinaria 02 del año 2026 del "2026-10-10" al "2026-10-09"
    Entonces la operación es rechazada indicando el campo "ends_on"
    Y no existe ninguna sesión registrada

  @CP16_03
  Escenario: Denegar la gestión de sesiones a un practicante
    Dado que A1 es un practicante ACADE activo
    Cuando A1 registra la sesión extraordinaria 01 del año 2026 con tema "Ensayo" y fechas Por confirmar
    Entonces la operación es denegada
    Y no existe ninguna sesión registrada

  @CP16_04
  Escenario: Exigir tema en una sesión extraordinaria
    Dado que F1 es un funcionario activo
    Cuando F1 registra la sesión extraordinaria 01 del año 2026 con tema "" y fechas Por confirmar
    Entonces la operación es rechazada indicando el campo "topic"
    Y no existe ninguna sesión registrada
