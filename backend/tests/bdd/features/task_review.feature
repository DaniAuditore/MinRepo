# language: es
Característica: Trabajo y estadísticas verificables
  @CU19 @CP19_01
  Escenario: Un practicante reporta término sin cerrar la tarea
    Dado una tarea En curso asignada a A1
    Cuando A1 reporta que terminó el trabajo
    Entonces la tarea queda Pendiente de revisión
    Y no queda Completada hasta la validación del funcionario
