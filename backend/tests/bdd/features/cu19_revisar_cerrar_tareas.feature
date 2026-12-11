# language: es
# CU-19 Revisar y cerrar tareas. RF-19 (SRS pp. 17-18), CU-19 (p. 47),
# CP-19-01..05 (pp. 74-75), RN-11. El primer escenario es el oficial del
# Anexo C (p. 87), @CU19 @CP19_01; los demás amplían los CP del CU.
Característica: Trabajo y estadísticas verificables

  Antecedentes:
    Dado las cuentas sintéticas de ensayo F-D
    Y las sesiones sintéticas S24, S25 y S26
    Y la resolución baja RB con su versión V25 Editable

  @CU19 @CP19_01
  Escenario: Un practicante reporta término sin cerrar la tarea
    Dado una tarea En curso asignada a A1
    Cuando A1 reporta que terminó el trabajo
    Entonces la tarea queda Pendiente de revisión
    Y no queda Completada hasta la validación del funcionario

  @CU19 @CP19_01
  Escenario: El funcionario aprueba el cierre sin certificar la versión
    Dado una tarea En curso asignada a A1
    Y A1 reporta que terminó el trabajo
    Cuando F1 aprueba el cierre de la tarea
    Entonces la tarea queda Completada con revisor F1 y responsable A1
    Y V25 sigue Editable

  @CU19 @CP19_02
  Escenario: Impedir cierre directo de practicante
    Dado una tarea En curso asignada a A1
    Cuando A1 intenta marcar directamente Completada
    Entonces la operación es denegada
    Y la tarea sigue En curso

  @CU19 @CP19_03
  Escenario: Exigir observación al devolver
    Dado una tarea En curso asignada a A1
    Y A1 reporta que terminó el trabajo
    Cuando F1 devuelve la tarea sin observación
    Entonces la devolución es rechazada por el campo "observation"
    Y la tarea queda Pendiente de revisión

  @CU19 @CP19_04
  Escenario: Devolver trabajo observado
    Dado una tarea En curso asignada a A1
    Y A1 informa el avance "Primer avance"
    Y A1 reporta que terminó el trabajo
    Cuando F1 devuelve la tarea con la observación "Completar resumen"
    Entonces la tarea sigue En curso
    Y conserva el avance "Primer avance" y el motivo "Completar resumen"
    Y V25 sigue Editable

  @CU19 @CP19_05
  Escenario: Cerrar tarea propia
    Dado una tarea En curso asignada a F1
    Cuando F1 revisa y cierra su tarea
    Entonces la tarea queda Completada con revisor F1 y responsable F1
    Y V25 sigue Editable
