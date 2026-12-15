# Diseño previo de casos

Las solicitudes usan el cliente ASGI de FastAPI, con `Origin: https://psmr.test`, `X-PSMR-Request: 1`, JSON y la cookie de la sesión del actor cuando corresponde. `<PASSWORD>` representa la constante sintética de `tests.identity_support`. Q, R, V y los valores entre ángulos se sustituyen por los identificadores del fixture. S24 y S25 son sesiones ordinarias 01 de 2024 y 2025. Se reutiliza `tests.support.records.REQUEST` y una clave única por alta. Cada caso parte de un esquema migrado desde cero.

### IT-01 – Abrir una sesión persistente

**ID / Título:** IT-01 – Abrir una sesión persistente

**Integración:** Identidad ↔ sesiones de PostgreSQL.

**Precondiciones/Fixture:** D1 activa y sin sesiones. Cliente HTTPS vacío.

**Entrada:** `POST /api/auth/login {"identifier":"D1","password":"<PASSWORD>"}`

**Pasos:**

1. Proveer D1.
2. Enviar el ingreso.
3. Leer la sesión en otra transacción y consultar /api/auth/me con la cookie.

**Resultados esperados:** 200 con ID, rol Dirección e identidad de D1. Una sesión activa de ocho horas con el resumen SHA-256 de la cookie, que permite consultar la misma cuenta. Cookie Secure y HttpOnly. Sin cambios de cuenta ni auditoría adicional.

### IT-02 – Revertir un ingreso al fallar el commit

**ID / Título:** IT-02 – Revertir un ingreso al fallar el commit

**Integración:** Identidad ↔ sesiones de PostgreSQL.

**Precondiciones/Fixture:** D1 activa. Un trigger diferido tras insertar la sesión incrementa una secuencia testigo y provoca una excepción en PostgreSQL.

**Entrada:** `POST /api/auth/login {"identifier":"D1","password":"<PASSWORD>"}`

**Pasos:**

1. Instalar el fallo solo en la base efímera.
2. Enviar el ingreso válido.
3. Comprobar la secuencia y releer sesiones, cuenta y auditoría.
4. Retirar los objetos de prueba.

**Resultados esperados:** 500 genérico sin cookie. La secuencia registra una ejecución, lo que demuestra que la inserción llegó al commit. Cero sesiones confirmadas y cuenta y auditoría intactas.

### IT-03 – Aprobar y registrar una resolución

**ID / Título:** IT-03 – Aprobar y registrar una resolución

**Integración:** Clasificación ↔ resoluciones y versiones.

**Precondiciones/Fixture:** F1 envió Q en revisión 1, Pendiente. D1 autenticada. S25 existe. Sin resoluciones.

**Entrada:** `POST /api/classification-requests/{Q}/decision {"decision":"aprobar","expected_revision":1,"sensitivity":"alta","year":2025,"session_id":"<S25>"}`

**Pasos:**

1. Aprobar Q como D1.
2. Capturar los dos ID.
3. Consultar la decisión, los enlaces, la revisión inicial y los eventos confirmados.

**Resultados esperados:** 200, Aprobada y replayed falso. Una decisión de D1, una resolución alta ligada a Q y una versión Editable para S25. Revisión 1 vacía de D1 y tres eventos de aprobación y creación con los objetos correctos.

### IT-04 – Impedir una reaprobación incompatible

**ID / Título:** IT-04 – Impedir una reaprobación incompatible

**Integración:** Clasificación ↔ resoluciones y versiones.

**Precondiciones/Fixture:** D1 ya aprobó Q en revisión 1 para S25 con sensibilidad alta.

**Entrada:** `POST /api/classification-requests/{Q}/decision {"decision":"aprobar","expected_revision":1,"sensitivity":"baja","year":2025,"session_id":"<S25>"}`

**Pasos:**

1. Aprobar con alta.
2. Guardar el estado confirmado.
3. Repetir con baja y comparar las filas de negocio y auditoría.

**Resultados esperados:** 409 con «La aprobación registrada tiene otros datos». Se conserva la decisión alta y sus vínculos. Sin nuevas resoluciones, versiones, revisiones ni eventos.

### IT-05 – Guardar una edición con tarea activa

**ID / Título:** IT-05 – Guardar una edición con tarea activa

**Integración:** Tareas ↔ revisiones de versión.

**Precondiciones/Fixture:** V de R es Editable, con revisión 1 vacía. D1 asignó una tarea a F1, en curso.

**Entrada:** `PUT /api/versions/{V}/work {"expected_revision":1,"changes":{"summary":"Síntesis F1"}}`

**Pasos:**

1. Autenticar a F1.
2. Guardar la síntesis.
3. Releer historial, tarea y auditoría por una conexión independiente.

**Resultados esperados:** 200 con V, número 2, autor F1 y síntesis exacta. Se preservan la revisión 1 y la tarea. Un evento resolution_version.edited vincula R y V e identifica al autor y el cambio de resumen entre 1 y 2.

### IT-06 – Rechazar la sobrescritura de otro editor

**ID / Título:** IT-06 – Rechazar la sobrescritura de otro editor

**Integración:** Tareas ↔ revisiones de versión.

**Precondiciones/Fixture:** F1 y F2 tienen tareas activas sobre V. F2 abrió la revisión 1 y F1 guardó la 2.

**Entrada:** `PUT /api/versions/{V}/work {"expected_revision":1,"changes":{"summary":"Cambio F2"}}`

**Pasos:**

1. Abrir V como F2.
2. Guardar la síntesis como F1.
3. Intentar guardar con la lectura anterior de F2 y comparar con el estado previo al intento.

**Resultados esperados:** 409 con «Otro usuario guardó una revisión. Recargue antes de volver a editar». La revisión 2 de F1 sigue vigente. Sin tercera revisión, cambios en tareas ni evento adicional.

### IT-07 – Agregar un período conservando el anterior

**ID / Título:** IT-07 – Agregar un período conservando el anterior

**Integración:** Resoluciones ↔ períodos y sesiones CDH.

**Precondiciones/Fixture:** R fue creada por D1 para S25 con su revisión inicial. F1 autenticado. S24 existe.

**Entrada:** `POST /api/resolutions/{R}/versions {"year":2024,"session_id":"<S24>"}`

**Pasos:**

1. Registrar S24 como F1.
2. Capturar el ID.
3. Leer ambas versiones, revisiones y auditoría después del commit.

**Resultados esperados:** 201 con ID nuevo, año 2024, S24, etiqueta Ordinaria 01/2024 y estado Editable. Se conserva V25. Solo una versión nueva de R, su revisión 1 vacía de F1 y un evento de creación asociado a R y S24.

### IT-08 – Evitar un período duplicado

**ID / Título:** IT-08 – Evitar un período duplicado

**Integración:** Resoluciones ↔ períodos y sesiones CDH.

**Precondiciones/Fixture:** R tiene una versión 2025/S25 creada por D1. F1 autenticado.

**Entrada:** `POST /api/resolutions/{R}/versions {"year":2025,"session_id":"<S25>"}`

**Pasos:**

1. Tomar la instantánea.
2. Solicitar la combinación existente con F1.
3. Releer la resolución, los períodos, las revisiones y la auditoría.

**Resultados esperados:** 409 con «Ya existe una versión para esa resolución, año y sesión». Una sola V25 y una revisión inicial. Sin cambios de autor, datos ni eventos.
