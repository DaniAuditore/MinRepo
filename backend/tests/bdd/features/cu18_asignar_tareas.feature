# language: es
# CU-18 Asignar y seguir tareas. RF-18 (SRS p. 17), CU-18 (p. 46),
# CP-18-01..04 (pp. 73-74). Datos F-D, F-S, F-R, F-V y F-T (p. 53).
Característica: Asignar y seguir tareas
  Como Dirección o funcionario
  Quiero asignar tareas trazables sobre objetos de trabajo
  Para registrar responsabilidad y avance sin conceder permisos indebidos

  Antecedentes:
    Dado las cuentas sintéticas de ensayo F-D
    Y las sesiones sintéticas S24, S25 y S26
    Y la resolución baja RB con su versión V25 Editable

  @CU18 @CP18_01
  Escenario: Asignar una tarea de versión y seguir su avance
    Cuando F1 intenta guardar la tarea F-T para A1 sobre V25 sin título
    Entonces la tarea es rechazada por el campo "title"
    Y no existe ninguna tarea
    Cuando F1 guarda la tarea F-T para A1 sobre V25
    Entonces existe una tarea En curso con responsable A1 y objeto V25
    Y la tarea no tiene fecha límite
    Cuando A1 informa el avance "Resumen completado"
    Entonces F1 consulta la tarea con el avance "Resumen completado" de A1
    Y el historial registra la asignación de A1 por F1

  @CU18 @CP18_02
  Escenario: Denegar delegación entre funcionarios
    Cuando F1 guarda la tarea F-T para F2 sobre V25
    Entonces la operación es denegada
    Y no existe ninguna tarea

  @CU18 @CP18_03
  Escenario: Denegar autoasignación de practicante
    Cuando A1 guarda la tarea F-T para A1 sobre V25
    Entonces la operación es denegada
    Y no existe ninguna tarea

  @CU18 @CP18_04
  Escenario: Registrar autoasignación de funcionario
    Cuando F1 guarda la tarea F-T para F1 sobre V25
    Entonces existe una tarea En curso con responsable F1 y objeto V25
    Y el historial registra la asignación de F1 por F1

  @CU18
  Escenario: Dirección asigna a un funcionario
    Cuando D1 guarda la tarea F-T para F2 sobre V25
    Entonces existe una tarea En curso con responsable F2 y objeto V25

  @CU18
  Escenario: Rechazar un responsable sin acceso a la sensibilidad
    Dado la resolución media RM
    Cuando D1 guarda la tarea F-T para P1 sobre RM
    Entonces la tarea es rechazada por el campo "assignee_id"
    Y no existe ninguna tarea
