# language: es
Característica: Edición y validación de versiones
  @CU08 @CT01
  Escenario: Evitar sobrescritura de trabajo ajeno
    Dado que F1 y F2 abrieron la misma revisión Editable con permisos y tareas activas
    Y F1 guardó un cambio
    Cuando F2 intenta guardar sobre la revisión anterior
    Entonces PSMR informa un conflicto
    Y el cambio de F1 no es sobrescrito
