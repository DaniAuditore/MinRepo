# language: es
Característica: Administración y acceso con cuentas individuales
  @CU02 @CP02_02
  Escenario: Proteger la última cuenta activa de Dirección
    Dado que D1 es la única cuenta activa de Dirección
    Cuando D1 intenta desactivar su cuenta
    Entonces la operación es rechazada
    Y D1 permanece activa con rol Dirección

  @CU01 @CP01_01
  Escenario: Iniciar y cerrar sesión
    Dado que F1 inició sesión con credenciales válidas
    Cuando F1 consulta su sesión y cierra sesión
    Entonces la sesión anterior de F1 ya no permite una consulta protegida
