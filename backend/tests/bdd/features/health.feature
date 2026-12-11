# language: es
@infraestructura
Característica: Disponibilidad de la API
  Escenario: Consultar si la API está activa
    Cuando consulto el recurso de salud de la API
    Entonces recibo el código HTTP 200
    Y el cuerpo JSON indica que el estado es "ok"
