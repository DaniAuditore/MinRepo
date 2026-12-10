# language: es
@CU06
Característica: Crear directamente una resolución
  Dirección crea una resolución clasificada con su primera versión de año y sesión,
  sin solicitud previa. Guardar el alta no la certifica.

  Antecedentes:
    Dado las cuentas sintéticas de ensayo F-D
    Y las sesiones sintéticas S24, S25 y S26

  @CP06_01
  Escenario: Crear directamente
    Cuando D1 crea directamente "Ensayo Salud" ítem "III" con sensibilidad "media" para 2025 y S25
    Entonces existe una resolución media con su versión Editable 2025/S25
    Y la resolución no proviene de una solicitud ni queda certificada

  @CP06_02
  Escenario: Impedir alta sin clasificación
    Cuando D1 crea directamente "Ensayo Salud" ítem "III" con sensibilidad "" para 2025 y S25
    Entonces el alta es rechazada indicando el campo "sensitivity"
    Y no existe ninguna resolución ni versión

  @CP06_03
  Escenario: Denegar alta directa de funcionario
    Cuando F1 crea directamente "Ensayo Salud" ítem "III" con sensibilidad "media" para 2025 y S25
    Entonces el alta es denegada
    Y no existe ninguna resolución ni versión
