# language: es
Característica: Consulta de trazabilidad
  @CU23 @CP23_02 @CP23_04
  Escenario: Diferenciar auditoría global de historial autorizado
    Dado que existe una resolución baja y F1 inició sesión
    Cuando F1 consulta auditoría global
    Entonces PSMR deniega la vista global pero muestra el historial de esa resolución
