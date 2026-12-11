# language: es
@CU05
Característica: Resolver clasificación y crear registro
  Dirección aprueba, devuelve o rechaza solicitudes. La aprobación crea de forma
  consistente la resolución clasificada y su primera versión Editable.

  Antecedentes:
    Dado las cuentas sintéticas de ensayo F-D
    Y las sesiones sintéticas S24, S25 y S26

  # Escenario oficial del Anexo C del SRS 1.2 (p. 86).
  @CT02
  Escenario: Repetir una aprobación sin duplicar el alta
    Dado una solicitud con datos mínimos, año, sesión y sensibilidad aprobables
    Cuando Dirección aprueba la solicitud
    Y repite la misma operación de aprobación
    Entonces existe una sola resolución creada por esa solicitud
    Y existe una sola primera versión Editable

  @CP05_01
  Escenario: Aprobar y crear automáticamente
    Dado una solicitud con datos mínimos, año, sesión y sensibilidad aprobables
    Cuando Dirección aprueba la solicitud
    Entonces la solicitud queda Aprobada y referencia la resolución creada
    Y la primera versión Editable corresponde a 2025 y S25

  @CP05_02
  Escenario: Exigir motivo de devolución
    Dado una solicitud Q1 pendiente de F1
    Cuando D1 decide "devolver" Q1 con observación ""
    Entonces la decisión es rechazada indicando el campo "observation"
    Y Q1 sigue Pendiente sin resolución creada

  @CP05_03
  Escenario: Denegar aprobación de funcionario
    Dado una solicitud Q1 pendiente de F1
    Cuando F1 intenta aprobar Q1
    Entonces la decisión es denegada
    Y Q1 sigue Pendiente sin resolución creada

  @CP05_04
  Escenario: Devolver con observación
    Dado una solicitud Q1 pendiente de F1
    Cuando D1 decide "devolver" Q1 con observación "Completar referencia"
    Entonces Q1 queda "Devuelta" conservando el motivo "Completar referencia"
    Y no existe ninguna resolución ni versión

  @CP05_05
  Escenario: Rechazar con observación
    Dado una solicitud Q1 pendiente de F1
    Cuando D1 decide "rechazar" Q1 con observación "Fuera del alcance del repositorio"
    Entonces Q1 queda "Rechazada" conservando el motivo "Fuera del alcance del repositorio"
    Y no existe ninguna resolución ni versión

  @CP05_06
  Escenario: Exigir sesión al aprobar
    Dado una solicitud Q1 pendiente de F1
    Cuando D1 aprueba Q1 con sensibilidad baja y año 2025 sin sesión
    Entonces la decisión es rechazada indicando el campo "session_id"
    Y Q1 sigue Pendiente sin resolución creada
