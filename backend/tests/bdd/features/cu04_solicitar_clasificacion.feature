# language: es
@CU04
Característica: Solicitar clasificación previa
  El funcionario solicita clasificación antes de registrar contenido.
  Una solicitud no crea resolución ni versión.

  Antecedentes:
    Dado las cuentas sintéticas de ensayo F-D

  @CP04_01
  Escenario: Solicitar clasificación sin año ni sesión
    Cuando F1 solicita clasificación de "Ensayo Salud" ítem "III" con contexto "Seguimiento académico" y referencia "SIM/REF/1"
    Entonces la solicitud queda Pendiente para decisión de Dirección
    Y no existe ninguna resolución ni versión

  @CP04_02
  Escenario: Rechazar una solicitud sin referencia
    Cuando F1 solicita clasificación de "Ensayo Salud" ítem "III" con contexto "Seguimiento académico" y referencia ""
    Entonces la solicitud es rechazada indicando el campo "reference"
    Y no existe ninguna solicitud registrada

  @CP04_03
  Escenario: Denegar la solicitud de un practicante
    Cuando A1 solicita clasificación de "Ensayo Salud" ítem "III" con contexto "Seguimiento académico" y referencia "SIM/REF/1"
    Entonces la solicitud es denegada
    Y no existe ninguna solicitud registrada

  @CP04_04
  Escenario: Corregir y reenviar una solicitud devuelta
    Dado que la solicitud Q1 de F1 fue devuelta por "Referencia insuficiente"
    Cuando F1 corrige Q1 con la referencia "SIM/REF/3" y la reenvía
    Entonces Q1 vuelve a quedar Pendiente con la corrección trazada
    Y un nuevo intento de F1 de editar Q1 es rechazado mientras está pendiente
    Y no existe ninguna resolución ni versión
