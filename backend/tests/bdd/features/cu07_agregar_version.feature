# language: es
@CU07
Característica: Agregar versión de período
  Dirección y funcionarios agregan una versión Editable de un nuevo año y sesión
  a una resolución no bloqueada, sin alterar el historial ni duplicar la clave.

  Antecedentes:
    Dado las cuentas sintéticas de ensayo F-D
    Y las sesiones sintéticas S24, S25 y S26
    Y la resolución baja RB "Ensayo Agua" con su versión V25 de 2025 y S25

  @CP07_01
  Escenario: Agregar período
    Cuando F1 agrega a RB la versión del año 2024 y la sesión S24
    Entonces RB tiene una sola versión Editable para 2024 y S24
    Y la versión V25 permanece sin cambios

  @CP07_02
  Escenario: Impedir duplicado
    Cuando F1 agrega a RB la versión del año 2025 y la sesión S25
    Entonces la versión es rechazada por duplicada
    Y RB conserva una sola versión para 2025 y S25

  @CP07_03
  Escenario: Denegar alta por practicante
    Cuando A1 agrega a RB la versión del año 2024 y la sesión S24
    Entonces la versión es denegada
    Y RB conserva una sola versión para 2025 y S25

  @CP07_04
  Escenario: Rechazar sesión inexistente
    Cuando F1 agrega a RB la versión del año 2026 y una sesión SX inexistente
    Entonces la versión es rechazada indicando el campo "session_id"
    Y RB conserva una sola versión para 2025 y S25
