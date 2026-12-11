# language: es
Característica: Asignar y seguir tareas
  @CU18 @CP18_01
  Escenario: Asignar tarea de versión y consultar el avance
    Dado que F1 puede asignar una versión Editable de sensibilidad baja a A1
    Cuando F1 intenta asignarla sin título y después completa los datos
    Y A1 informa un avance
    Entonces F1 consulta la tarea en curso y el avance de A1
