# language: es
Característica: Edición y validación de versiones
  @CU08 @CP08_01
  Escenario: Guardar y volver a consultar una revisión asignada
    Dado que F1 y F2 abrieron la misma revisión Editable con permisos y tareas activas
    Cuando F1 guarda y vuelve a consultar su revisión de trabajo
    Entonces V25 sigue Editable y conserva la revisión original y el cambio de F1

  @CU08 @CP08_02 @CT01
  Escenario: Evitar sobrescritura de trabajo ajeno
    Dado que F1 y F2 abrieron la misma revisión Editable con permisos y tareas activas
    Y F1 guardó un cambio
    Cuando F2 intenta guardar sobre la revisión anterior
    Entonces PSMR informa un conflicto
    Y el cambio de F1 no es sobrescrito

  @CU08 @CP08_03
  Escenario: Denegar edición sin tarea sobre la versión
    Dado que F1 puede leer RB pero no tiene tarea sobre V25
    Cuando F1 intenta guardar sobre la revisión original
    Entonces se deniega el guardado y la revisión original queda intacta

  @CU08 @CP08_04
  Escenario: Dirección agrega una etiqueta sin alterar el certificado vigente
    Dado que V25 conserva un certificado vigente y una copia Editable
    Cuando Dirección crea Salud y consulta el catálogo
    Entonces Salud está disponible para selección
    Y el certificado vigente y su historial permanecen intactos

  @CU08 @CP08_05
  Escenario: Funcionario aplica Agua a la copia de trabajo
    Dado que V25 conserva un certificado vigente y una copia Editable
    Y que F1 tiene tarea activa sobre V25 y Agua existe en el catálogo
    Cuando F1 abre la copia, aplica Agua y guarda con la revisión esperada
    Entonces la nueva revisión de trabajo de F1 contiene Agua
    Y el certificado vigente y su historial permanecen intactos

  @CU08 @CP08_06
  Escenario: Impedir que un funcionario amplíe el catálogo
    Dado que F1 tiene tarea activa sobre V25 y Agua existe en el catálogo
    Cuando F1 intenta crear Salud
    Entonces se deniega el alta y solo Agua permanece en el catálogo
