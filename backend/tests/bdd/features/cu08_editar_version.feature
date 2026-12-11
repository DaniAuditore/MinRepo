# language: es
# CU-08 Editar versión asignada. RF-08 (SRS p. 13), CU-08 (p. 36),
# CP-08-01..06 (pp. 62-63), RN-07. El primer escenario es el oficial del
# Anexo C (p. 87), @CU08 @CT01; los demás cubren los CP del CU.
Característica: Edición y validación de versiones

  Antecedentes:
    Dado las cuentas sintéticas de ensayo F-D
    Y las sesiones sintéticas S24, S25 y S26
    Y la resolución baja RB con su versión V25 Editable

  @CU08 @CT01
  Escenario: Evitar sobrescritura de trabajo ajeno
    Dado que F1 y F2 abrieron la misma revisión Editable con permisos y tareas activas
    Y F1 guardó un cambio
    Cuando F2 intenta guardar sobre la revisión anterior
    Entonces PSMR informa un conflicto
    Y el cambio de F1 no es sobrescrito

  @CU08 @CP08_01
  Escenario: Guardar revisión asignada
    Dado una tarea En curso de F1 sobre V25
    Cuando F1 guarda el resumen "Resumen corregido de ensayo" indicando r1
    Entonces V25 conserva el resumen "Resumen corregido de ensayo" con autor F1 en r2
    Y r1 queda trazable
    Y V25 sigue Editable

  @CU08 @CP08_02
  Escenario: Rechazar sobrescritura
    Dado que F1 y F2 abrieron la misma revisión Editable con permisos y tareas activas
    Y F1 guardó el resumen "Uno"
    Cuando F2 guarda el resumen "Dos" indicando r1
    Entonces PSMR informa un conflicto
    Y persiste "Uno" en r2

  @CU08 @CP08_03
  Escenario: Exigir tarea activa
    Dado F1 tiene acceso a RB sin tarea activa sobre V25
    Cuando F1 guarda el resumen "Resumen nuevo" indicando r1
    Entonces la operación es denegada
    Y V25 permanece en r1 sin cambios

  @CU08 @CP08_04
  Escenario: Mantener catálogo de etiquetas
    Cuando D1 crea la etiqueta "Salud"
    Entonces la etiqueta "Salud" queda disponible para selección

  @CU08 @CP08_05
  Escenario: Aplicar etiqueta autorizada
    Dado la etiqueta "Agua" existe en el catálogo
    Y una tarea En curso de F1 sobre V25
    Cuando F1 aplica la etiqueta "Agua" y guarda indicando r1
    Entonces la revisión de trabajo r2 tiene la etiqueta "Agua"
    Y r1 no tiene etiquetas

  @CU08 @CP08_06
  Escenario: Impedir catálogo a funcionario
    Cuando F1 crea la etiqueta "Salud"
    Entonces la operación es denegada
    Y el catálogo no contiene "Salud"
