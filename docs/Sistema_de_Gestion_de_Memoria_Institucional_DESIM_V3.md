<!-- Archivo convertido desde PDF a Markdown. -->

<!-- Página 1 -->
# Especificación de requisitos de software
**Proyecto:**
Repositorio Digital DESIM

<!-- Página 2 -->
Ficha del documento

|Descripción del cambio|Responsable|Versión|Fecha|
|---|---|---|---|
|Creación del documento y estructura<br>base. Redacción de la Sección 1.1<br>(Propósito) y Sección 1.2 (Alcance).|Sebastian Aillapan|v1.0.|15/04/2026|
|Redacción de la Sección 1<br>(Introducción), Sección 1.3 (Personal<br>involucrado) y Sección 1.4 (Definiciones,<br>acrónimos y abreviaturas).|Daniel Opazo|v1.0|22/04/2026|
|Redacción de la Sección 1.5<br>(Referencias) y Sección 1.6 (Resumen).<br>Revisión ortográfica y de formato del<br>documento completo.|Joaquín Aravena|v1.0|24/04/2026|
|Resolución de comentarios del Avance<br>01 en Sección 1: corrección de<br>redacción a tercera persona,<br>incorporación de citas bibliográficas en<br>la introducción y clarificación del<br>alcance.|Daniel Opazo|v2.0|2026/06/08|
|Redacción de las secciones 2.1<br>(Perspectiva del producto), 2.2<br>(Funcionalidad del producto) y 2.4<br>(Restricciones).|Sebastián Aillapán|v2.0|2026/06/10|
|Redacción de las secciones 2.3<br>(Características de los usuarios), 2.5<br>(Suposiciones y dependencias) y 2.6<br>(Evolución previsible del sistema).<br>Revisión final del documento.|Joaquín Aravena|v2.0|2026/06/12|
|Entrega final: ajuste de alcance a<br>RF-01/RF-02/RF-03; corrección<br>DIDEHU; actualización de ISO/IEC<br>25010-9126 y Sommerville; ajuste de<br>DCU, RNF, mockups y BPMN.|Equipo|v3.0|2026/07/03|

Documento validado por las partes en fecha:

|Por el cliente|Por la empresa suministradora|
|---|---|
|||
|Fdo. D./ Dña|Fdo. D./Dña|

<!-- Página 3 -->
Contenido

1 Introducción..............................................................................................................................3

1.1 Propósito...........................................................................................................................4
1.2 Alcance............................................................................................................................. 4
1.3 Personal involucrado........................................................................................................ 5
1.4 Definiciones, acrónimos y abreviaturas............................................................................ 6
1.5 Referencias.......................................................................................................................6
1.6 Resumen...........................................................................................................................7
2 Descripción general................................................................................................................. 7

2.1 Perspectiva del producto.................................................................................................. 7
2.2 Funcionalidad del producto...............................................................................................8
2.3 Características de los usuarios.........................................................................................8
2.4 Restricciones.....................................................................................................................9
2.5 Suposiciones y dependencias........................................................................................ 10
2.6 Evolución previsible del sistema..................................................................................... 11
3 Requisitos específicos.............................................................................................11

3.1 Requisitos comunes de los interfaces............................................................... 11

3.1.1 Interfaces de usuario.................................................................................11
3.1.2 Interfaces de hardware............................................................................. 12
3.1.3 Interfaces de software...............................................................................12
3.1.4 Interfaces de comunicación...................................................................... 12
3.2 Requisitos funcionales (especificación detallada)............................................. 12

RF-01: Consultar memoria histórica de resoluciones........................................12
RF-02: Registrar y actualizar ficha de resolución.............................................. 13
RF-03: Solicitar, revisar, certificar e inmovilizar ficha de resolución.................. 14
3.3 Requisitos no funcionales..................................................................................16

3.3.1 Requisitos de rendimiento........................................................................ 16
3.3.2 Seguridad..................................................................................................16
3.3.3 Fiabilidad y Disponibilidad........................................................................ 17
3.3.4 Mantenibilidad y Portabilidad....................................................................17
3.4 Otros requisitos..................................................................................................17
4 Apéndices (Anexos)................................................................................................. 18

4.1 Anexo A: Diagrama y Especificación de Casos de Uso.................................... 18
UC02: Visualizar memoria histórica.........................................................................19
UC03: Mostrar estadísticas y patrones detectados.................................................20
UC04: Actualizar ficha de resolución.......................................................................21
UC05: Programar actividades CDH.........................................................................22
UC06: Emitir reporte de avance de tareas.............................................................. 24
UC07: Asignar tareas de carga de datos.................................................................25
UC08: Verificar integridad de memoria histórica..................................................... 26
4.2 Anexo B: Indicadores de Calidad NFR (ISO 25010 y Sommerville)..................27

<!-- Página 4 -->
4.3 Anexo C: Diseño de Interfaces Gráficas (UI Mockups)..................................... 29
4.4 Anexo D: Modelado de Procesos de Negocio (BPMN)..................................... 31

4.4.1 Proceso de Negocio Crítico Identificado...................................................31
4.4.2 Descripción de Actores y Tareas Asociadas.............................................31
4.4.3 Elementos del Diagrama de Procesos (BPMN)........................................32

4.4.3.1. Identificación de los Roles (Swimlanes)......................................... 32
4.4.3.2. Actividades, Tipo y Subactividades.................................................32
4.4.3.3. Decisiones al Interior del Proceso (Gateways)...............................33
4.4.3.4. Eventos al Interior del Proceso.......................................................34
4.4.4. Representación Gráfica del Proceso (BPMN 2.0)................................... 34

<!-- Página 5 -->
## 1 Introducción

El Departamento de Sistemas Multilaterales de Protección de Derechos Humanos y Asuntos
Bilaterales (DESIM), dependiente de la División de Derechos Humanos (DIDEHU) del
Ministerio de Relaciones Exteriores de Chile, es el organismo responsable de coordinar la
postura oficial del Estado ante el Consejo de Derechos Humanos (CDH) de las Naciones
Unidas.
En la diplomacia multilateral contemporánea, la información constituye un recurso
estratégico y la capacidad de gestionar con eficiencia representa un componente práctico
de soberanía (Aliante, 2025, p. 62). Actualmente, el DESIM enfrenta una vulnerabilidad
crítica derivada de la dispersión documental y la dependencia de la memoria individual de
sus funcionarios. La información estratégica se encuentra fragmentada en plataformas
informales como correos electrónicos, planillas de cálculo y el sistema MOFI utilizado como
repositorio impropio (Aliante, 2025, p. 15). Esta situación genera ineficiencias operativas
significativas: reconstruir los antecedentes de una sola resolución requiere, en promedio, 11
minutos y más de 75 interacciones manuales, lo que evidencia una transición pendiente
desde la búsqueda reconstructiva hacia la consulta focalizada (Aliante, 2025, p. 62).
El proyecto Repositorio Digital DESIM surge como una solución de transformación digital
diseñada para centralizar, estandarizar y proteger la memoria institucional, fortaleciendo la
coherencia de la política exterior de Chile en materia de derechos humanos. La Ley N.º
21.180 sobre Transformación Digital del Estado (2022) establece los lineamientos para la
digitalización de los procedimientos administrativos, proporcionando el marco normativo que
sustenta esta iniciativa.

### 1.1 Propósito

El propósito del presente documento es especificar de manera formal, verificable y

trazable los requerimientos de software para el sistema "Repositorio Digital
DESIM", conforme al estándar IEEE 830-1998. El documento busca establecer una
base técnica clara para el desarrollo de una herramienta orientada a transformar la
gestión del conocimiento documental del DESIM en un activo de inteligencia
institucional.

La audiencia de este documento incluye:

- Diplomáticos y funcionarios del DESIM/MINREL: usuarios finales encargados

de la carga, consulta y validación de información.
  - Equipo de desarrollo: responsables de la implementación técnica de la

plataforma.
  - Mesa de Transformación Digital (MTD): contraparte institucional encargada de

supervisar la compatibilidad tecnológica del sistema con los estándares del
Ministerio.

### 1.2 Alcance

El sistema "Repositorio Digital DESIM" corresponde a una plataforma web

centralizada para la gestión, consulta y preservación de la memoria institucional
asociada a las resoluciones del Consejo de Derechos Humanos de las Naciones
Unidas.

Dentro del alcance formal de este Avance 3, y por definición de la asignatura, se

especifican únicamente tres requerimientos funcionales principales:

<!-- Página 6 -->
- Consulta de memoria histórica: búsqueda centralizada de resoluciones y

antecedentes mediante metadatos como código, año, sesión, postura de Chile
y sensibilidad política. Esta función corresponde al RF-01.
  - Registro y actualización de fichas: creación y edición de fichas de resolución

bajo la Matriz C/E/D (Constante, Estable y Dinámica), permitiendo registrar
antecedentes diplomáticos de forma homogénea y trazable. Esta función
corresponde al RF-02.
  - Revisión, certificación e inmovilización de fichas: validación electrónica interna

por parte del Director DIDEHU y bloqueo de edición ordinaria una vez
certificada la ficha. Esta función corresponde al RF-03.

Como soporte transversal de seguridad, el sistema considera control de acceso

basado en roles (RBAC) y bitácora de auditoría asociados a los tres requerimientos
funcionales anteriores.

Quedan fuera del alcance funcional formal de este Avance 3 los módulos de

calendario, tablero Kanban, reportes avanzados y estadísticas históricas. Dichos
componentes se mantienen exclusivamente como proyección evolutiva del sistema
para fases posteriores.

Fuera de alcance: el sistema no automatiza decisiones diplomáticas, no sustituye el

juicio profesional de los funcionarios en la redacción de instrucciones oficiales y no
implementa integraciones automáticas con MOFI mientras no sean validadas por la
MTD.

### 1.3 Personal involucrado

|Nombre|Daniel Opazo|
|---|---|
|Rol|Analista Líder|
|Categoría profesional|Ing. Informático (E)|
|Responsabilidades|Entrevistas con stakeholders y diseño de arquitectura.|
|Información de contacto|d.opazo03@ufromail.cl|
|Validación|Revisión interna del alcance, coherencia con documento<br>base y arquitectura general.|

|Nombre|Sebastián Aillapan|
|---|---|
|Rol|Analista|
|Categoría profesional|Ing. Informático (E)|
|Responsabilidades|Especificación de requerimientos funcionales.|
|Información de contacto|s.aillapan01@ufromail.cl|
|Validación|Revisión interna de requisitos funcionales y consistencia<br>con RF-01, RF-02 y RF-03.|

|Nombre|Joaquín Aravena|
|---|---|
|Rol|Analista|
|Categoría profesional|Ing. Informático (E)|
|Responsabilidades|Validación de interfaces y control de calidad documental.|
|Información de contacto|j.aravena08@ufromail.cl|
|Validación|Revisión interna de interfaces, anexos, formato y control<br>documental.|

<!-- Página 7 -->
### 1.4 Definiciones, acrónimos y abreviaturas

CDH: Consejo de Derechos Humanos de las Naciones Unidas.

C/E/D: Modelo de datos que clasifica la información en Constante, Estable o

Dinámica.

DESIM: Departamento de Sistemas Multilaterales de Protección de Derechos

Humanos y Asuntos Bilaterales.

DIDEHU: División de Derechos Humanos del Ministerio de Relaciones Exteriores.

MISGIN: Misión Permanente de Chile ante los Organismos Internacionales en

Ginebra.

MINREL: Ministerio de Relaciones Exteriores de Chile.

MOFI: Mensajería Oficial con el Servicio Exterior.

MTD: Mesa de Transformación Digital del Ministerio de Relaciones Exteriores.

RBAC: Role-Based Access Control; control de acceso basado en roles.

VBA: Visual Basic for Applications, lenguaje utilizado en las macros de la Ficha

Digital inicial.

ACADE: Academia Diplomática de Chile.

BPMN: Business Process Model and Notation; notación estándar para el modelado

de procesos de negocio.

SRS: Software Requirements Specification; especificación de requisitos de

software.

### 1.5 Referencias

|Referencia|Título|Ruta|Fecha|Autor|
|---|---|---|---|---|
|1|Fortaleciendo la postura<br>internacional de Chile en DD.HH:<br>Un proyecto de optimización y<br>transformación digital para el<br>DESIM. Universidad de Chile.|- Repositorio U.de<br>Chile, acceso<br>privado.|2025|Aliante, C.|
|2|IEEE Std 830-1998, IEEE<br>Recommended Practice for<br>Software Requirements<br>Specifications.|- IEEE Xplore<br>Digital Library|1998|IEEE Std.|

<!-- Página 8 -->
|3|Ley N.º 21.180 sobre<br>Transformación Digital del<br>Estado.|- Biblioteca del<br>Congreso<br>Nacional de Chile<br>(LeyChile)|2022|Estado de Chile|
|---|---|---|---|---|
|4|ISO 9241-11:2018, Ergonomics<br>of human-system interaction —<br>Part 11: Usability.|- Organización<br>Internacional de<br>Normalización<br>(ISO)|2018|ISO|
|5|ISO/IEC 25010:2011, Systems<br>and software engineering -<br>SQuaRE - System and software<br>quality models|- Organización<br>Internacional de<br>Normalización<br>(ISO/IEC)|2011|ISO/IEC|
|6|SO/IEC 9126-1:2001, Software<br>engineering - Product quality -<br>Part 1: Quality model|- Organización<br>Internacional de<br>Normalización<br>(ISO/IEC)|2001|ISO/IEC|
|7|Software Engineering, 10th ed|- Pearson.|2016|Sommerville, I.|

### 1.6 Resumen

El presente documento describe la especificación de requerimientos de software

para el sistema "Repositorio Digital DESIM", conforme al estándar IEEE 830-1998.
La Sección 1 establece el contexto, propósito, alcance, actores involucrados,
definiciones y referencias. La Sección 2 presenta la descripción general del
producto, sus usuarios, restricciones, suposiciones, dependencias y evolución
previsible. La Sección 3 contiene la especificación de requisitos funcionales y no
funcionales dentro del alcance formal del Avance 3. La Sección 4 incorpora los
anexos exigidos por la pauta: Diagrama de Casos de Uso con documentación
asociada, indicadores de cumplimiento de NFR según ISO/IEC 25010 e ISO/IEC
9126, diseño de interfaces gráficas y procesos de negocio modelados en BPMN.

## 2 Descripción general

### 2.1 Perspectiva del producto

El Repositorio Digital DESIM no constituye un sistema aislado, sino una plataforma web
concebida para operar dentro del ecosistema tecnológico existente del Ministerio de
Relaciones Exteriores (MINREL). En el alcance formal de este Avance 3, el sistema se
posiciona como componente central de consulta, registro, actualización y certificación de
fichas de memoria institucional asociadas a resoluciones del Consejo de Derechos
Humanos.
En la operativa actual, la información de resoluciones del CDH se encuentra dispersa en
tres fuentes principales: el sistema MOFI, planillas de cálculo en Microsoft Excel y
documentos almacenados en carpetas compartidas. El Repositorio Digital DESIM
centraliza información proveniente de estas fuentes mediante carga controlada,
migración inicial o mecanismos de exportación autorizados por la institución. La
integración automática con MOFI queda sujeta a validación técnica de la MTD.

|Sistema de Información|Descripción de la integración|
|---|---|

<!-- Página 9 -->
|S.I. MOFI / Planillas / Drive|Fuente de antecedentes históricos y datos de<br>resoluciones. En el alcance de este Avance 3, el<br>sistema centraliza esta información mediante carga<br>controlada, migración inicial o exportación autorizada,<br>no mediante integración automática obligatoria.|
|---|---|
|S.I. Usuarios y Roles|Sistema de gestión de credenciales y roles. Provee la<br>autenticación base y la validación RBAC para controlar<br>consulta, edición y certificación.|
|S.I. Base Histórica de Ficha|sBase de datos del repositorio que almacena fichas de<br>resolución, metadatos, estados de revisión, bitácora de<br>cambios y documentos de respaldo asociados.|

El sistema se estructura en módulos acotados al alcance de los tres requerimientos
funcionales especificados:

|Módulo|Descripción|
|---|---|
|Módulo transversal RBAC|Gestión de autenticación, autorización y permisos<br>diferenciados por rol institucional. Actúa como soporte<br>de seguridad para todos los casos de uso, no como<br>requerimiento funcional independiente.|
|Módulo de Consulta<br>Histórica|Consulta y visualización de fichas de resolución<br>mediante metadatos, filtros y pestañas cronológicas.<br>Corresponde a RF-01.|
|Módulo de Registro y<br>Actualización de Fichas|Creación y edición de fichas de resolución según la<br>Matriz C/E/D, con validaciones lógicas y registro de<br>trazabilidad. Corresponde a RF-02.|
|Módulo de Revisión y<br>Certificación|Solicitud de validación, revisión sustantiva del Director<br>DIDEHU, certificación mediante validación electrónica<br>interna y bloqueo de edición ordinaria. Corresponde a<br>RF-03.|

Las entradas principales del sistema corresponden a antecedentes de resoluciones del
CDH, tales como documentos, borradores, instrucciones de postura, reportes de
votación y metadatos diplomáticos. Las salidas corresponden a listas de coincidencias,
fichas de resolución consolidadas, fichas actualizadas y fichas certificadas con bloqueo
de edición ordinaria.

### 2.2 Funcionalidad del producto

A continuación se resumen las funcionalidades principales organizadas por procesos de
negocio dentro del alcance de los tres requerimientos funcionales declarados.
Proceso transversal: Gestión de acceso y permisos institucionales
Controla el ingreso mediante un modelo RBAC que diferencia permisos entre cuatro
niveles de usuario: Director DIDEHU (Nivel 1), Funcionario DESIM (Nivel 2), Practicante
ACADE (Nivel 3) y Practicante Pregrado (Nivel 4). Este proceso actúa como soporte de
seguridad y precondición para los casos de uso funcionales.

Proceso 1: Consulta de memoria histórica de resoluciones

<!-- Página 10 -->
Permite localizar y visualizar fichas de resolución basadas en la Matriz C/E/D,
reemplazando la reconstrucción manual desde MOFI, Excel y carpetas compartidas por
una consulta focalizada.

Proceso 2: Registro y actualización de fichas de resolución
Permite crear y editar fichas de resolución con validaciones lógicas, registro de autor,
fecha, hora y estado, manteniendo la trazabilidad de las modificaciones.

Proceso 3: Revisión, certificación e inmovilización de fichas
Permite que el Funcionario DESIM solicite revisión y que el Director DIDEHU apruebe,
rechace o certifique la ficha mediante validación electrónica interna, dejando registro en
bitácora.
Proyección evolutiva fuera del alcance funcional formal
La planificación CDH, el tablero Kanban, los reportes avanzados y las estadísticas
históricas se consideran módulos proyectados para fases posteriores, no como
requerimientos funcionales formales de este Avance 3.

### 2.3 Características de los usuarios

A continuación se describen los perfiles de usuario que interactuarán con el sistema,
incluyendo su formación, habilidades técnicas, actividades principales y nivel de acceso
dentro del modelo RBAC.

|Tipo de usuario|Director DIDEHU (Nivel 1 — Administrador)|
|---|---|
|Formación|Formación diplomática superior; experiencia en gestión de<br>relaciones internacionales y derechos humanos.|
|Habilidades|Gestión institucional avanzada; conocimiento profundo del<br>contexto político del CDH. Nivel de competencia digital<br>intermedio.|
|Actividades|Validar contenido crítico, revisar fichas listas para<br>validación, aprobar o rechazar registros, certificar fichas e<br>inmovilizar su edición ordinaria.|

|Tipo de usuario|Funcionario DESIM (Nivel 2 — Operativo)|
|---|---|
|Formación|Formación diplomática; experiencia operativa en la<br>coordinación MISGIN–DIDEHU.|
|Habilidades|Usuario principal del sistema. Capacidad analítica para la<br>reconstrucción de antecedentes históricos. Nivel de<br>competencia digital intermedio-alto.|
|Actividades|Consultar historial de versiones, cruzar metadatos mediante<br>filtros, crear y actualizar fichas, enviar solicitudes de<br>validación y corregir observaciones.|

|Tipo de usuario|Practicante ACADE (Nivel 3 — Apoyo)|
|---|---|
|Formación|Estudiante de la Academia Diplomática de Chile; formación<br>en relaciones internacionales en curso.|
|Habilidades|Habilidades digitales avanzadas. Trabajo estructurado y<br>sistemático.|
|Actividades|Cargar información histórica asignada, completar campos<br>de ficha según la Matriz C/E/D y actualizar registros<br>permitidos según su nivel de autorización.|

<!-- Página 11 -->
|Tipo de usuario|Practicante Pregrado (Nivel 4 — Digitador)|
|---|---|
|Formación|Estudiante universitario de pregrado; conocimientos básicos<br>en gestión de datos.|
|Habilidades|Nivel de privilegio más restrictivo (principio de mínimo<br>privilegio). Competencia digital básica-intermedia.|
|Actividades|Ingresar datos básicos exclusivamente en resoluciones de<br>baja sensibilidad asignadas, bajo principio de mínimo<br>privilegio y sin acceso a certificación.|

### 2.4 Restricciones

A continuación se describen las limitaciones y condiciones que deben considerarse
durante el diseño y desarrollo del sistema.

Restricciones normativas y legales

El sistema debe cumplir con la Ley N.º 21.180 sobre Transformación Digital
del Estado, digitalizando los procedimientos administrativos asociados al
registro, consulta y validación de antecedentes.
El tratamiento de datos personales debe ajustarse a la Ley N.º 19.628 sobre
Protección de la Vida Privada.
El sistema debe ser compatible con los estándares tecnológicos definidos por
la Mesa de Transformación Digital (MTD) del Ministerio de Relaciones
Exteriores.
La clasificación de sensibilidad de las resoluciones debe respetar los
protocolos de seguridad de la información del MINREL.
Restricciones de seguridad

El sistema debe implementar un modelo RBAC de cuatro niveles. La validación
de rol será obligatoria en cada acceso funcional.
Las fichas certificadas por el Director DIDEHU deben quedar bloqueadas
contra edición ordinaria de forma inmediata.
El sistema debe registrar automáticamente la trazabilidad de cambios,
incluyendo autor, fecha, hora, acción y estado anterior/posterior, en una
bitácora de auditoría no editable por usuarios operativos.
Las resoluciones clasificadas como de alta sensibilidad política solo podrán ser
visualizadas o editadas por usuarios autorizados según el modelo RBAC.
Restricciones técnicas

El sistema debe integrarse con las credenciales institucionales existentes del
MINREL para la autenticación de usuarios.
La plataforma debe ser accesible mediante navegadores web estándar, sin
requerir la instalación de software adicional en los equipos de los funcionarios.
El diseño de la base de datos debe implementar la Matriz C/E/D (Constante,
Estable y Dinámica) como esquema de clasificación de los campos de las
fichas de resolución.
Toda integración automática con MOFI deberá ser validada previamente por la
MTD.
Restricciones operativas

La carga inicial de datos históricos deberá realizarse bajo supervisión de
funcionarios DESIM, respetando los niveles de sensibilidad definidos para cada
resolución.
El sistema deberá enviar notificaciones automáticas al Director DIDEHU
cuando se solicite la validación de una ficha lista para revisión.

<!-- Página 12 -->
### 2.5 Suposiciones y dependencias

A continuación se identifican los factores externos que, de modificarse, podrían afectar
los requerimientos del sistema. Estas suposiciones y dependencias deben ser
monitoreadas durante el ciclo de vida del proyecto.
Suposiciones

Los usuarios disponen de conexión permanente a la intranet del MINREL.
Los funcionarios del DESIM y DIDEHU poseen credenciales institucionales
vigentes.
La estructura básica de roles del DESIM se mantendrá estable durante el
período de desarrollo e implementación del sistema.
Los datos históricos almacenados en Excel, Drive y MOFI son legibles y
estructurables para la migración o carga controlada.
Los navegadores web utilizados por los funcionarios soportan tecnologías web
estándar.
La MTD aprobará la implementación del sistema dentro del ecosistema
tecnológico del MINREL.
Dependencias

|Sistema de Información|Descripción de la integración|
|---|---|
|S.I. Usuarios y Roles|La autenticación del sistema depende de la<br>disponibilidad del servidor institucional de credenciales<br>del MINREL.|
|S.I. MOFI / Planillas / Drive|La migración y consulta de antecedentes históricos<br>depende de mecanismos de exportación, carga<br>controlada o autorización técnica definida por la MTD.|
|S.I. Base Histórica de Fichas|El almacenamiento de fichas, metadatos, estados de<br>revisión y bitácora depende de una base de datos<br>institucional aprobada.|
|Infraestructura de red<br>MINREL|El sistema depende de la disponibilidad de la<br>infraestructura de red del Ministerio para su operación<br>desde Santiago y Ginebra.|

Si alguno de estos factores se modifica, por ejemplo, si MOFI dejara de estar disponible
  - si la estructura organizacional del DESIM fuera reorganizada, la presente
especificación de requerimientos deberá ser revisada y actualizada para reflejar las
nuevas condiciones.

### 2.6 Evolución previsible del sistema

El Repositorio Digital DESIM ha sido diseñado con una arquitectura parametrizable que
permite su evolución progresiva. La presente especificación formaliza el alcance del
Avance 3 en torno a tres requerimientos funcionales: consulta histórica,
registro/actualización de fichas y revisión/certificación. Las capacidades adicionales se
consideran fases posteriores.
Fase 1 — Institucionalización del núcleo funcional actual
En la fase actual se consolida el uso de la Ficha Digital, el control de acceso RBAC
básico, la consulta de memoria histórica y el flujo de certificación e inmovilización de
fichas. Esta fase establece la cultura de datos y el estándar de registro que sustentará el
desarrollo futuro del repositorio.

<!-- Página 13 -->
Fase 2 — Despliegue operativo y desarrollo tecnológico
Una vez validado el núcleo funcional, se contempla el desarrollo progresivo de
capacidades complementarias, tales como planificación de actividades CDH,
seguimiento interno de carga, reportes operativos y mejoras de usabilidad. Estas
capacidades no forman parte de los requerimientos funcionales formales de este Avance
## 3 Fase 3 — Transferencia, consolidación y escalamiento
La tercera fase proyecta el escalamiento del repositorio como estándar ministerial,
incluyendo parametrización para otras misiones permanentes, integración autorizada
con sistemas institucionales y capacidades analíticas avanzadas. Estas mejoras
dependerán de la aprobación técnica de la MTD y de la existencia de una base histórica
suficientemente consolidada.

## 3 Requisitos específicos

En esta sección se detallan las especificaciones completas para los tres requerimientos
funcionales críticos identificados para el Repositorio Digital DESIM.

### 3.1 Requisitos comunes de los interfaces

#### 3.1.1 Interfaces de usuario

La interfaz de usuario del Repositorio Digital DESIM se implementará como una
aplicación web responsive. El diseño seguirá los estándares de interfaces de gobierno
digital de Chile (diseño sobrio, tipografía legible y alto contraste).
Elementos clave de la UI:
- Layout principal: Una estructura de dos paneles. A la izquierda, una barra
lateral(Sidebar) de navegación fija con accesos rápidos. A la derecha, el área de
contenido principal y la barra superior (Topbar) de estado.
- Sistema de visualización: Uso de pestañas de navegación horizontal para
organizar la información histórica por años y periodos correspondientes.
- Formularios inteligentes: Uso de campos de texto con autocompletado y
validaciones lógicas para mitigar la fatiga cognitiva del usuario y prevenir errores de
digitación.

#### 3.1.2 Interfaces de hardware

El software no requiere interfaces de hardware especializadas en el lado del cliente.
Funcionará en computadores institucionales estándar de la Cancillería (PC de
escritorio y laptops).
Lado servidor: requerirá infraestructura de hosting institucional aprobada por la MTD
del MINREL. La capacidad específica de cómputo deberá definirse en la etapa de
diseño técnico y pruebas de carga.

#### 3.1.3 Interfaces de software

Entorno de ejecución: el sistema operará sobre la plataforma web institucional
definida por la MTD, priorizando compatibilidad con intranet y bajo costo incremental.
Base de datos: el sistema utilizará un motor relacional o equivalente aprobado por la
institución, estructurado según la Matriz C/E/D y los criterios de trazabilidad definidos.
Integraciones: el sistema considerará inicialmente carga controlada o importación
autorizada de antecedentes provenientes de MOFI, Excel y carpetas compartidas.
Toda integración automática con MOFI deberá ser validada previamente por la MTD.

<!-- Página 14 -->
#### 3.1.4 Interfaces de comunicación

Protocolo de red: el intercambio de información entre cliente y servidor deberá
realizarse mediante canal seguro institucional, preferentemente HTTPS en la intranet
ministerial.
Seguridad del canal: el cifrado, certificados y políticas de comunicación deberán
ajustarse a los estándares vigentes definidos por MINREL y la MTD.

### 3.2 Requisitos funcionales (especificación detallada)

En esta sección se detallan las especificaciones completas para los tres requerimientos
funcionales críticos identificados para el Repositorio Digital DESIM.

### RF-01: Consultar memoria histórica de resoluciones

|Número de requisito|RF-01|
|---|---|
|**Nombre de requisito**<br>|Consultar memoria histórica de resoluciones|
|**Tipo **<br>|X Requisito☐ Restricción|
|**Fuente del requisito**<br>|Foro 12 / Stakeholders|
|**Prioridad del requisito**<br>|X Alta/Esencial☐ Media/Deseado☐<br>Baja/Opcional|
|**Justificación**<br> <br>|Este requerimiento es crítico porque responde<br>directamente al problema de la dispersión de<br>información histórica del DESIM en múltiples<br>fuentes (MOFI, Excel, Drive). Permite<br>centralizar la búsqueda, reduciendo los<br>tiempos de consulta de 11 minutos a menos<br>de 2 minutos.|
|**Secuencia de Operaciones**<br> <br> <br> <br> <br>|1. El usuario inicia sesión y accede al módulo<br>de búsqueda.<br>2. El usuario escribe criterios en el buscador<br>por metadatos con autocompletado (nombre,<br>código, año, sesión, postura de Chile,<br>sensibilidad).<br>3. El sistema sugiere términos coincidentes<br>mientras se escribe.<br>4. El sistema busca en la base de fichas<br>históricas y muestra una lista de coincidencias<br>según permisos RBAC.<br>5. El usuario selecciona la resolución<br>deseada.<br>6. El sistema despliega la Ficha Digital<br>consolidada con sus versiones cronológicas y<br>documentos asociados.|
|**Entradas Necesarias**<br>|Criterio de búsqueda (código de resolución,<br>temática, año, sesión CDH), rol de usuario<br>(para filtros de sensibilidad), filtros opcionales<br>de estado.|

<!-- Página 15 -->
|Salidas Generadas|Lista de coincidencias en pantalla, Ficha<br>Digital inteligente (datos constantes, estables<br>y dinámicos) y archivos adjuntos asociados.|
|---|---|
|**Relaciones E/S**<br> <br>|La cadena ingresada en la barra de búsqueda<br>se procesa contra la base de datos indexada.<br>Si existe coincidencia autorizada, el sistema<br>recupera el identificador único de la ficha y<br>despliega sus metadatos clasificados en<br>pestañas cronológicas.|
|**Excepciones**<br> <br>|Si no hay coincidencias, muestra 'No se<br>encontraron registros'. Si el usuario no tiene<br>permisos suficientes para una resolución de<br>alta sensibilidad, el sistema oculta el registro o<br>bloquea la visualización con un mensaje de<br>advertencia.|

### RF-02: Registrar y actualizar ficha de resolución

|Número de requisito|RF-02|
|---|---|
|**Nombre de requisito**<br>|Registrar y actualizar ficha de resolución|
|**Tipo **<br>|X Requisito☐ Restricción|
|**Fuente del requisito**<br>|Foro 12 / Stakeholders|
|**Prioridad del requisito**<br>|X Alta/Esencial☐ Media/Deseado☐<br>Baja/Opcional|
|**Justificación**<br> <br>|Permite alimentar y mantener al día la<br>memoria institucional de forma estructurada.<br>Las reglas de validación en la carga evitan la<br>inconsistencia lógica de los datos de votación<br>y postura de Estado.|
|**Secuencia de Operaciones**<br> <br><br> <br> <br>|1. El usuario accede al formulario de creación<br>o edición de Ficha.<br>2. El usuario completa los datos Constantes<br>(Código, título, sesión CDH).<br>3. El usuario completa los datos Estables<br>(Periodicidad, órgano emisor, nivel de<br>sensibilidad).<br>4. El usuario completa los datos Dinámicos<br>(Postura de Chile, tipo de adopción, votación,<br>observaciones de la negociación).<br>5. El sistema ejecuta validaciones lógicas en<br>tiempo real (por ejemplo, activa el campo<br>'Voto' solo si el tipo de adopción es 'Votación').<br>6. El usuario guarda los cambios.<br>7. El sistema registra autor, fecha y hora de la<br>modificación.|

<!-- Página 16 -->
|Entradas Necesarias|Datos constantes, estables y dinámicos de la<br>resolución; documentos PDF de respaldo;<br>credenciales del usuario.|
|---|---|
|**Salidas Generadas**<br>|Ficha de resolución creada o actualizada en la<br>base de datos, registro de auditoría (bitácora<br>de cambios), mensaje de confirmación de<br>guardado exitoso.|
|**Relaciones E/S**<br>|Los campos del formulario se guardan bajo el<br>modelo Matriz C/E/D. La relación dinámica de<br>adopción condiciona la obligatoriedad del voto<br>de Chile.|
|**Excepciones**<br> <br>|Si faltan campos obligatorios o hay<br>inconsistencias, el botón de guardado se<br>deshabilita y se muestran advertencias<br>visuales en rojo. Si el usuario intenta editar<br>una ficha bloqueada/certificada, el sistema<br>bloquea los campos.|

### RF-03: Solicitar, revisar, certificar e inmovilizar ficha de resolución

|Número de requisito|RF-03|
|---|---|
|**Nombre de requisito**<br>|Solicitar, revisar, certificar e inmovilizar ficha|
|**Tipo **<br>|X Requisito☐ Restricción|
|**Fuente del requisito**<br>|Foro 12 / Director DIDEHU|
|**Prioridad del requisito**<br>|X Alta/Esencial☐ Media/Deseado☐<br>Baja/Opcional|
|**Justificación**<br> <br>|Asegura la integridad y validez institucional de<br>la información registrada. La certificación<br>bloquea la edición ordinaria de la ficha y<br>mantiene trazabilidad de la aprobación,<br>reduciendo el riesgo de alteraciones no<br>autorizadas frente a la rotación de personal.|

<!-- Página 17 -->
|Secuencia de Operaciones|1. El analista (Funcionario DESIM) marca una<br>ficha completa y envía una solicitud de<br>validación.<br>2. El sistema envía una notificación<br>automática al Director DIDEHU.<br>3. El Director inicia sesión, accede a la<br>bandeja de pendientes y selecciona la ficha.<br>4. El Director evalúa la ficha y presiona el<br>botón 'Certificar e Inmovilizar'.<br>5. El sistema solicita confirmación mediante<br>validación electrónica interna.<br>6. El sistema cambia el estado a 'Certificada',<br>bloquea la edición ordinaria para los roles<br>operativos y registra la acción en bitácora.|
|---|---|
|**Entradas Necesarias**<br>|ID de la ficha en estado 'Lista para revisión',<br>credenciales del Director DIDEHU y<br>confirmación de validación electrónica interna.|
|**Salidas Generadas**<br>|Estado de la ficha actualizado a 'Certificada',<br>registro de validación en bitácora, bloqueo del<br>formulario para edición ordinaria y notificación<br>de cierre enviada al analista.|
|**Relaciones E/S**<br> <br>|La acción de certificación actualiza el estado<br>de la ficha y activa restricciones de edición<br>según permisos RBAC. La ficha certificada<br>continúa siendo consultable por usuarios<br>autorizados.|
|**Excepciones**<br> <br>|Si el Director rechaza la ficha, debe ingresar<br>una observación obligatoria y el sistema<br>devuelve el registro a estado 'Editable' para el<br>Funcionario DESIM. Si un usuario no<br>autorizado intenta certificar, el sistema<br>rechaza la petición y registra el intento en<br>bitácora.|

### 3.3 Requisitos no funcionales

#### 3.3.1 Requisitos de rendimiento

|Número de requisito|RNF-01|
|---|---|
|**Nombre de requisito**<br>|Eficiencia de desempeño en la consulta de<br>antecedentes|
|**Tipo**<br>|☐ Requisito    X Restricción|

<!-- Página 18 -->
|Fuente del requisito|Foro 11 / Evaluación|
|---|---|
|**Prioridad del requisito**<br>|X Alta/Esencial☐ Media/Deseado☐<br>Baja/Opcional|
|**Descripción**<br>|El sistema debe procesar búsquedas por<br>metadatos con autocompletado y mostrar la<br>información consolidada en un tiempo máximo<br>de 120 segundos.|
|**Métrica de Medición**<br>|Tiempo promedio de consulta = Hora de<br>visualización de ficha - Hora de inicio de<br>búsqueda.|
|**Criterio de Aceptación**<br>|Menor o igual a 120 segundos en promedio.<br>Óptimo: menos de 60 segundos con no más<br>de 3 clics.|

#### 3.3.2 Seguridad

|3.3.2 Seguridad|Col2|
|---|---|
|**Número de requisito**<br>|RNF-02|
|**Nombre de requisito**<br>|Seguridad en el acceso, trazabilidad e<br>inmovilización|
|**Tipo **<br>|☐ Requisito    X Restricción|
|**Fuente del requisito**<br>|Foro 11 / Director DIDEHU|
|**Prioridad del requisito**<br>|X Alta/Esencial☐ Media/Deseado☐<br>Baja/Opcional|
|**Descripción**<br> <br>|Protección de datos mediante roles RBAC de<br>cuatro niveles, trazabilidad completa en<br>bitácora de auditoría no editable por usuarios<br>operativos e inmovilización de edición<br>ordinariapara fichas certificadas.|
|**Métrica de Medición**<br>|Tasa de accesos indebidos bloqueados<br>(100%), tasa de trazabilidad de cambios<br>(100%), tasa de inmovilización de fichas<br>(100%).|
|**Criterio de Aceptación**<br>|Bloqueo total del 100% de intentos no<br>autorizados y registro automático de todos los<br>cambios de datos en bitácora de auditoría.|

#### 3.3.3 Fiabilidad y Disponibilidad

Disponibilidad: La plataforma web del Repositorio Digital DESIM debe estar disponible

de forma continua para los usuarios en Santiago y Ginebra, garantizando un uptime

de 99.5% anual (excluyendo ventanas de mantenimiento planificado).

Fiabilidad: El sistema debe realizar respaldos automáticos diarios de la base de

datos. En caso de falla catastrófica, el tiempo objetivo de recuperación (RTO) no debe

superar las 4 horas y el punto objetivo de recuperación (RPO) no debe superar las 24

horas.

<!-- Página 19 -->
#### 3.3.4 Mantenibilidad y Portabilidad

Mantenibilidad: El código del sistema se estructurará de forma modular, separando la

lógica de presentación (frontend), la lógica de negocio (backend) y el acceso a datos.

Se requerirá documentación exhaustiva de las APIs internas.

Portabilidad: La interfaz web del sistema debe ser 100% compatible con los

navegadores web modernos más utilizados: Google Chrome, Mozilla Firefox,

Microsoft Edge y Apple Safari, sin requerir adaptaciones específicas.

### 3.4 Otros requisitos

Cumplimiento normativo (Ley de Transformación Digital): el sistema se construirá

conforme al principio de cero papel y a los lineamientos de interoperabilidad aplicables

de la Ley N.º 21.180, permitiendo que los antecedentes y respaldos documentales de las

resoluciones sean almacenados, validados y consultados digitalmente, sin asumir una

integración automatizada no aprobada.

## 4 Apéndices (Anexos)

### 4.1 Anexo A: Diagrama y Especificación de Casos de Uso

![Imagen de la página 19](desim_md_assets/page_19_image_1.png)

<!-- Página 20 -->
Figura: Diagrama de Casos de Uso (DCU) Corregido - Repositorio Digital DESIM

A continuación se presenta la plantilla de documentación para cada uno de los 8

Casos de Uso identificados en el DCU:

|ID|UC01|
|---|---|
|**Nombre**|Autenticar usuario RBAC|
|**Actores**|Director DIDEHU, Funcionario DESIM,<br>Practicante ACADE, Practicante Pregrado|
|**Descripción**|Permite a cualquier usuario del sistema iniciar<br>sesión mediante sus credenciales<br>institucionales. El sistema valida la identidad y<br>asigna los permisos correspondientes según el<br>rol definido en el Control de Acceso Basado en<br>Roles (RBAC). Este caso de uso es prerequisito<br>general para acceder a cualquier funcionalidad<br>del Repositorio Web DESIM.|
|**Precondición**|El usuario posee credenciales institucionales<br>válidas (usuario y contraseña). El sistema se<br>encuentra operativo y con conexión a la base de<br>datos de autenticación.|
|**Postcondición**|El usuario queda autenticado en el sistema con<br>una sesión activa. Se carga el perfil de permisos<br>RBAC correspondiente a su rol. El sistema<br>registra el evento de inicio de sesión en el log de<br>auditoría.|
|**Flujo principal**|1. El usuario accede a la pantalla de inicio de<br>sesión del Repositorio Web DESIM.<br>2. El usuario ingresa su nombre de usuario y<br>contraseña institucionales.<br>3. El sistema valida las credenciales contra el<br>directorio de usuarios.<br>4. El sistema identifica el rol asignado al usuario<br>(Director DIDEHU, Funcionario DESIM,<br>Practicante ACADE o Practicante Pregrado).<br>5. El sistema carga los permisos y restricciones<br>RBAC correspondientes al rol.<br>6. El sistema redirige al usuario a la vista<br>principal del repositorio según su rol.|
|**Flujo alternativo**|FA1 – Credenciales inválidas: En el paso 3, si<br>las credenciales no coinciden, el sistema<br>muestra un mensaje de error y solicita reingresar<br>los datos (máximo 3 intentos).<br>FA2 – Sesión ya activa: Si el usuario ya posee<br>una sesión activa en otro dispositivo, el sistema<br>solicita confirmación para cerrar la sesión<br>anterior.|
|**Flujo de excepción**|FE1 – Servicio no disponible: Si el directorio de<br>autenticación no responde en 10 segundos, el<br>sistema muestra un mensaje de error de<br>conectividad y registra el incidente.<br>FE2 – Cuenta bloqueada: Si se superan 3<br>intentos fallidos consecutivos, la cuenta queda<br>bloqueada temporalmente y se notifica al<br>administrador del sistema.|

<!-- Página 21 -->
|Prioridad|Alta|
|---|---|
|**Frecuencia de uso**|Múltiples veces al día por cada usuario activo.|
|**Reglas de negocio**|RN01: El sistema implementa RBAC con 4 roles<br>definidos: Director DIDEHU, Funcionario DESIM,<br>Practicante ACADE y Practicante Pregrado.<br>RN02: Las sesiones tienen un tiempo de<br>expiración de 8 horas de inactividad.<br>RN03: Las contraseñas deben cumplir la política<br>de seguridad institucional del Minrel.|

### UC02: Visualizar memoria histórica

|ID|UC02|
|---|---|
|**Nombre**|Visualizar memoria histórica|
|**Actores**|Funcionario DESIM, Practicante ACADE,<br>Practicante Pregrado|
|**Descripción**|Permite a los usuarios autorizados consultar y<br>navegar el repositorio de resoluciones y fichas<br>históricas del Consejo de Derechos Humanos<br>(CDH). El usuario puede buscar, filtrar por año,<br>sesión, ítem, posición de Chile y sensibilidad, y<br>visualizar el detalle completo de cada resolución<br>registrada.|
|**Precondición**|El usuario ha completado exitosamente el UC01<br>(Autenticar usuario RBAC). Existen resoluciones<br>registradas en la base de datos del sistema.|
|**Postcondición**|El usuario visualiza la lista de resoluciones<br>filtrada según sus criterios de búsqueda. El<br>sistema registra la consulta realizada en el log<br>de acceso.|
|**Flujo principal**|1. El usuario accede a la sección "Biblioteca" del<br>repositorio.<br>2. El sistema despliega la lista de resoluciones<br>disponibles ordenadas por nombre.<br>3. El usuario puede aplicar filtros: por categoría<br>temática, posición de Chile, año, ítem o texto<br>libre.<br>4. El sistema actualiza la lista de resultados en<br>tiempo real según los filtros aplicados.<br>5. El usuario selecciona una resolución de la<br>lista.<br>6. El sistema muestra la ficha completa de la<br>resolución con todos sus campos (nomenclatura,<br>sesión, copatrocinio, observaciones<br>MISGIN/DIDEHU, historial por año).<br>7. El usuario puede navegar entre años<br>históricos de la misma resolución.|
|**Flujo alternativo**|FA1 – Sin resultados: Si ninguna resolución<br>coincide con los filtros aplicados, el sistema<br>muestra el mensaje "No se encontraron<br>resoluciones" y sugiere ampliar los criterios.<br>FA2 – Exportar vista: El usuario puede solicitar<br>exportar la ficha visualizada como reporte<br>(UC06).|

<!-- Página 22 -->
|Flujo de excepción|FE1 – Error de carga: Si la base de datos no<br>responde, el sistema muestra un mensaje de<br>error y ofrece reintentar la operación.<br>FE2 – Permisos insuficientes: Si el usuario<br>intenta acceder a una resolución con<br>clasificación de sensibilidad superior a su rol, el<br>sistema deniega el acceso y notifica al<br>administrador.|
|---|---|
|**Prioridad**|Alta|
|**Frecuencia de uso**|Diariamente, múltiples veces por sesión de<br>trabajo.|
|**Reglas de negocio**|RN04: Las resoluciones se clasifican por<br>sensibilidad (Alta/Media/Baja) según la posición<br>de Chile (Core Group/En contra = Alta;<br>Abstención = Media; otros = Baja).<br>RN05: El historial por año permite consultar el<br>estado de la resolución en cada período<br>ordinario o especial del CDH.|

### UC03: Mostrar estadísticas y patrones detectados

|ID|UC03|
|---|---|
|**Nombre**|Mostrar estadísticas y patrones detectados|
|**Actores**|Director DIDEHU|
|**Descripción**|Permite al Director DIDEHU acceder a un panel<br>de estadísticas consolidadas sobre el<br>repositorio, incluyendo totales de resoluciones<br>registradas, distribución por sensibilidad,<br>posición de Chile por período y patrones de<br>votación detectados. Facilita la toma de<br>decisiones estratégicas para la unidad.|
|**Precondición**|El Director DIDEHU ha completado<br>exitosamente el UC01. Existen datos suficientes<br>en el repositorio para generar estadísticas<br>significativas.|
|**Postcondición**|El Director visualiza el panel de estadísticas<br>actualizado. El sistema registra el acceso al<br>módulo de estadísticas en el log de auditoría.|
|**Flujo principal**|1. El Director DIDEHU accede al módulo<br>"Estadísticas" desde la barra lateral de<br>navegación.<br>2. El sistema calcula y despliega los indicadores<br>consolidados:<br>   - Total de resoluciones registradas en el<br>repositorio.<br>   - Cantidad de resoluciones de alta<br>sensibilidad.<br>   - Distribución de votos de apoyo de Chile<br>(Core Group, Copatrocinio, Apoyo simple).<br>   - Cantidad de abstenciones y votos en contra.<br>3. El Director puede consultar estadísticas por<br>período de sesiones o año.<br>4. El sistema identifica y muestra patrones<br>recurrentes en la posición de Chile.|

<!-- Página 23 -->
|Flujo alternativo|FA1 – Filtro por período: El Director selecciona<br>un año o sesión específica para ver estadísticas<br>segmentadas de ese período.<br>FA2 – Sin datos suficientes: Si el repositorio<br>tiene menos de 5 resoluciones, el sistema<br>advierte que las estadísticas pueden no ser<br>representativas.|
|---|---|
|**Flujo de excepción**|FE1 – Error de cálculo: Si ocurre un error<br>durante el procesamiento estadístico, el sistema<br>muestra un mensaje de error y registra el<br>incidente en el log.|
|**Prioridad**|Media|
|**Frecuencia de uso**|Semanal o antes de sesiones del CDH.|
|**Reglas de negocio**|RN06: Solo el rol Director DIDEHU tiene acceso<br>al módulo completo de estadísticas.<br>RN07: Los patrones detectados se calculan<br>sobre el histórico completo del repositorio,<br>considerando todos los períodos de sesiones<br>registrados.|

### UC04: Actualizar ficha de resolución

|ID|UC04|
|---|---|
|**Nombre**|Actualizar ficha de resolución|
|**Actores**|Funcionario DESIM, Practicante ACADE|
|**Descripción**|Permite a los funcionarios y practicantes<br>autorizados crear nuevas fichas de resolución o<br>editar fichas existentes en el repositorio. Incluye<br>el ingreso de datos como nombre, ítem, posición<br>de Chile, composición del Core Group,<br>nomenclatura, sesión, tipo de adopción,<br>observaciones institucionales (MISGIN,<br>DIDEHU) y resumen ejecutivo.|
|**Precondición**|El usuario ha completado exitosamente el UC01<br>con rol Funcionario DESIM o Practicante<br>ACADE. Para editar: la resolución a actualizar<br>ya existe en el sistema.|
|**Postcondición**|La ficha de resolución queda creada o<br>actualizada en el repositorio con los nuevos<br>datos. El sistema registra la fecha de última<br>modificación y el usuario que realizó el cambio.<br>El historial anual de la resolución se actualiza<br>con los datos del período ingresado.|
|**Flujo principal**|1. El usuario accede al formulario de registro<br>(botón "+" en Biblioteca) o presiona "Editar"<br>desde la ficha de lectura de una resolución<br>existente.<br>2. El sistema presenta el formulario con los<br>campos correspondientes:<br>   - Nombre de la resolución, Ítem, Posición de<br>Chile.<br>   - Composición Core Group (selección de<br>países).<br>   - Periodicidad, Resumen ejecutivo.<br> - Año de referencia, Sesión, Nomenclatura|

<!-- Página 24 -->
|Col1|oficial y borrador.<br>- Copatrocinio, Tipo de adopción.<br>- Observaciones MISGIN, DIDEHU,<br>Observaciones (1), (2) y Adicionales.<br>3. El usuario completa o modifica los campos<br>requeridos.<br>4. El usuario presiona "Guardar".<br>5. El sistema valida que el nombre de la<br>resolución no esté vacío.<br>6. El sistema almacena los datos y actualiza el<br>historial anual de la resolución.<br>7. El sistema redirige al usuario a la ficha de<br>lectura de la resolución guardada.|
|---|---|
|**Flujo alternativo**|FA1 – Cancelar edición: El usuario presiona<br>"Cancelar y Volver" sin guardar, regresando a la<br>vista anterior sin modificar los datos.<br>FA2 – Agregar países al Core Group: El usuario<br>puede agregar múltiples países<br>seleccionándolos desde el desplegable; se<br>acumulan como etiquetas horizontales.|
|**Flujo de excepción**|FE1 – Campo obligatorio vacío: Si el nombre de<br>la resolución está vacío al guardar, el sistema<br>muestra un mensaje de validación y no procede<br>con el guardado.<br>FE2 – Error de almacenamiento: Si el sistema<br>no puede guardar los datos, muestra un<br>mensaje de error y solicita reintentar.|
|**Prioridad**|Alta|
|**Frecuencia de uso**|Durante cada período de sesiones del CDH (2–4<br>veces al año).|
|**Reglas de negocio**|RN08: Cada resolución puede tener múltiples<br>registros históricos, uno por año/período.<br>RN09: Los Practicantes Pregrado no tienen<br>permiso para crear ni editar fichas.<br>RN10: El sistema registra automáticamente la<br>fecha de modificación y el usuario responsable.|

### UC05: Programar actividades CDH

|ID|UC05|
|---|---|
|**Nombre**|Programar actividades CDH|
|**Actores**|Director DIDEHU|
|**Descripción**|Permite al Director DIDEHU gestionar y<br>programar las actividades institucionales<br>relacionadas con las sesiones del Consejo de<br>Derechos Humanos. Incluye la visualización del<br>calendario de sesiones ordinarias y especiales<br>del CDH, y la asignación de actividades<br>preparatorias por sesión.|
|**Precondición**|El Director DIDEHU ha completado<br>exitosamente el UC01. Existen sesiones CDH<br>registradas en el sistema.|
|**Postcondición**|Las actividades programadas quedan<br>registradas en el sistema asociadas a la sesión|

<!-- Página 25 -->
|Col1|CDH correspondiente. El equipo de trabajo<br>puede visualizar las actividades asignadas.|
|---|---|
|**Flujo principal**|1. El Director DIDEHU accede al módulo<br>"Sesiones" desde la barra lateral.<br>2. El sistema despliega la lista de sesiones CDH<br>registradas (ordinarias y especiales) con sus<br>fechas y estado (pasada, próxima, especial).<br>3. El Director selecciona una sesión para ver su<br>detalle.<br>4. El sistema expande la sesión mostrando las<br>resoluciones asociadas a ese período.<br>5. El Director puede programar actividades de<br>preparación para la sesión mediante el tablero<br>de tareas (UC07).<br>6. El sistema confirma el registro de las<br>actividades.|
|**Flujo alternativo**|FA1 – Filtro por tipo: El Director puede filtrar las<br>sesiones por tipo (Sesiones Ordinarias /<br>Sesiones Especiales) mediante el menú<br>desplegable.<br>FA2 – Búsqueda de sesión: El Director puede<br>buscar una sesión específica por nombre o<br>fecha mediante el campo de búsqueda.|
|**Flujo de excepción**|FE1 – Sin sesiones registradas: Si no existen<br>sesiones en el sistema, el sistema muestra el<br>mensaje "No hay sesiones disponibles".<br>FE2 – Sesión sin resoluciones: Si la sesión<br>seleccionada no tiene resoluciones asociadas, el<br>sistema lo indica con el mensaje "No hay<br>resoluciones registradas para esta sesión".|
|**Prioridad**|Media|
|**Frecuencia de uso**|Antes de cada período de sesiones del CDH<br>(3–4 veces al año).|
|**Reglas de negocio**|RN11: Solo el Director DIDEHU puede<br>programar actividades CDH.<br>RN12: Las sesiones se clasifican como<br>Ordinarias o Especiales según el calendario<br>oficial del Consejo de Derechos Humanos de la<br>ONU.|

<!-- Página 26 -->
### UC06: Emitir reporte de avance de tareas

|ID|UC06|
|---|---|
|**Nombre**|Emitir reporte de avance de tareas|
|**Actores**|Funcionario DESIM, Practicante ACADE,<br>Practicante Pregrado|
|**Descripción**|Permite a los usuarios generar y visualizar un<br>reporte consolidado del estado de avance de las<br>tareas asignadas en el tablero Kanban del<br>sistema. El reporte refleja el progreso por<br>columna de estado (Sin empezar, Urgente, En<br>progreso, Completado) y permite al equipo<br>comunicar el avance al Director.|
|**Precondición**|El usuario ha completado exitosamente el UC01.<br>Existen tareas registradas en el tablero Kanban<br>del sistema.|
|**Postcondición**|El usuario visualiza el reporte de estado de<br>tareas actualizado. El sistema registra la<br>generación del reporte en el log de actividad.|
|**Flujo principal**|1. El usuario accede al módulo "Tareas" desde el<br>ícono de tablero en la barra superior.<br>2. El sistema despliega el tablero Kanban con<br>las 4 columnas de estado:<br>   - Sin empezar (etiqueta azul).<br>   - Urgente (etiquetas azul + roja).<br>   - En progreso (etiquetas azul + roja + amarilla).<br>   - Completado (etiquetas azul + roja + amarilla<br>+ verde +✓).<br>3. El usuario visualiza las tarjetas de tarea en<br>cada columna con fecha y responsable.<br>4. El usuario puede mover una tarea de columna<br>arrastrándola (drag & drop) para actualizar su<br>estado.<br>5. El sistema actualiza las etiquetas de estado<br>de la tarea automáticamente según la columna<br>de destino.|
|**Flujo alternativo**|FA1 – Agregar nueva tarea: El usuario presiona<br>"Añade una tarea" en cualquier columna e<br>ingresa el título de la nueva tarea.<br>FA2 – Retroceder estado: El usuario puede<br>arrastrar una tarea a una columna anterior para<br>indicar que requiere revisión.|
|**Flujo de excepción**|FE1 – Sin tareas registradas: Si el tablero no<br>tiene tareas, cada columna aparece vacía con el<br>botón de agregar disponible.<br>FE2 – Error al actualizar: Si el sistema no puede<br>guardar el cambio de estado, muestra un<br>mensaje de error y revierte la posición de la<br>tarjeta.|
|**Prioridad**|Media|
|**Frecuencia de uso**|Semanalmente o según requerimiento del<br>Director DIDEHU.|
|**Reglas de negocio**|RN13: Las etiquetas de estado son<br>acumulativas: cada columna agrega una nueva<br>etiqueta de color a las etiquetas previas (azul →<br>+ roja→ + amarilla→ + verde).|

<!-- Página 27 -->
|Col1|RN14: El avance de tareas se persiste<br>localmente en el navegador del usuario.|
|---|---|

### UC07: Asignar tareas de carga de datos

|ID|UC07|
|---|---|
|**Nombre**|Asignar tareas de carga de datos|
|**Actores**|Director DIDEHU|
|**Descripción**|Permite al Director DIDEHU crear y asignar<br>tareas específicas de carga y actualización de<br>datos a los funcionarios y practicantes del<br>equipo DESIM. Las tareas se registran en el<br>tablero Kanban del sistema con un responsable<br>y fecha asignada.|
|**Precondición**|El Director DIDEHU ha completado<br>exitosamente el UC01. Existen usuarios con<br>roles de Funcionario DESIM, Practicante<br>ACADE o Practicante Pregrado registrados en el<br>sistema.|
|**Postcondición**|La tarea queda registrada en la columna "Sin<br>empezar" del tablero Kanban con el responsable<br>y la fecha asignada. El responsable puede<br>visualizar la tarea asignada al acceder al módulo<br>de Tareas. El sistema envía una notificación al<br>responsable de la tarea.|
|**Flujo principal**|1. El Director DIDEHU accede al módulo<br>"Tareas" desde el ícono del tablero.<br>2. El sistema despliega el tablero Kanban con<br>las columnas de estado.<br>3. El Director presiona "Añade una tarea" en la<br>columna "Sin empezar".<br>4. El sistema solicita ingresar el título de la tarea.<br>5. El Director ingresa el título descriptivo de la<br>tarea de carga de datos.<br>6. El sistema registra la tarea con estado "Sin<br>empezar", etiqueta azul, fecha actual y las<br>iniciales del Director como responsable.<br>7. El sistema muestra la notificación de la nueva<br>tarea asignada en el panel de notificaciones de<br>los usuarios del equipo.|
|**Flujo alternativo**|FA1 – Reasignar tarea: El Director puede<br>modificar una tarea existente para cambiar el<br>responsable o la fecha límite.<br>FA2 – Agregar tarea urgente: El Director puede<br>crear directamente en la columna "Urgente" si la<br>tarea requiere atención inmediata.|
|**Flujo de excepción**|FE1 – Título vacío: Si el Director no ingresa<br>título para la tarea, el sistema cancela la<br>creación sin registrar cambios.<br>FE2 – Error de persistencia: Si el sistema no<br>puede guardar la tarea, muestra un mensaje de<br>error y solicita reintentar.|
|**Prioridad**|Alta|
|**Frecuencia de uso**|Antes y durante cada período de sesiones del<br>CDH.|

<!-- Página 28 -->
|Reglas de negocio|RN15: Solo el Director DIDEHU puede asignar<br>tareas a otros miembros del equipo.<br>RN16: Las tareas se notifican automáticamente<br>al usuario receptor mediante el panel de<br>notificaciones del sistema.<br>RN17: El tablero Kanban refleja en tiempo real el<br>estado de avance de todas las tareas del<br>equipo.|
|---|---|

### UC08: Verificar integridad de memoria histórica

|ID|UC08|
|---|---|
|**Nombre**|Verificar integridad de memoria histórica|
|**Actores**|Director DIDEHU|
|**Descripción**|Permite al Director DIDEHU revisar y verificar<br>que la información almacenada en el repositorio<br>sea completa, consistente y confiable. Incluye la<br>revisión de fichas con datos incompletos, la<br>validación de nomenclaturas y la identificación<br>de resoluciones que requieren actualización.|
|**Precondición**|El Director DIDEHU ha completado<br>exitosamente el UC01. Existen resoluciones<br>registradas en el repositorio.|
|**Postcondición**|El Director obtiene un reporte de estado de<br>integridad del repositorio. Las fichas con datos<br>incompletos quedan identificadas para su<br>corrección. El sistema registra la verificación<br>realizada en el log de auditoría.|
|**Flujo principal**|1. El Director DIDEHU accede al módulo de<br>Estadísticas del repositorio.<br>2. El sistema despliega los indicadores de<br>completitud del repositorio:<br>   - Total de resoluciones registradas.<br>   - Resoluciones con campos críticos<br>incompletos (nomenclatura, sesión, posición).<br>   - Resoluciones sin datos históricos<br>actualizados para el período vigente.<br>3. El Director identifica las resoluciones que<br>requieren verificación o actualización.<br>4. El Director accede directamente a las fichas<br>con inconsistencias para revisar su contenido<br>(UC02).<br>5. Si detecta errores, el Director delega la<br>corrección mediante una tarea (UC07) o edita<br>directamente la ficha (UC04).<br>6. El sistema confirma la integridad de los datos<br>verificados.|
|**Flujo alternativo**|FA1 – Corrección directa: Si el Director tiene<br>permisos de edición, puede corregir<br>directamente la ficha sin delegar la tarea.<br>FA2 – Repositorio íntegro: Si todas las fichas<br>están completas, el sistema muestra el mensaje<br>"No se detectaron inconsistencias en el<br>repositorio".|

<!-- Página 29 -->
|Flujo de excepción|FE1 – Error de consulta: Si el sistema no puede<br>acceder a los datos para verificar la integridad,<br>muestra un mensaje de error y registra el<br>incidente.<br>FE2 – Repositorio vacío: Si no existen<br>resoluciones registradas, el sistema advierte que<br>no es posible realizar la verificación de<br>integridad.|
|---|---|
|**Prioridad**|Media|
|**Frecuencia de uso**|Mensual o antes de cada sesión oficial del CDH.|
|**Reglas de negocio**|RN18: Solo el Director DIDEHU puede ejecutar<br>la verificación de integridad.<br>RN19: Los campos críticos que deben estar<br>completos son: nombre, ítem, posición de Chile,<br>sesión y nomenclatura oficial.<br>RN20: La verificación no modifica datos; solo<br>identifica inconsistencias para su corrección<br>posterior.|

### 4.2 Anexo B: Indicadores de Calidad NFR (ISO 25010 y
Sommerville)

En esta sección se clasifican los Requerimientos No Funcionales (RNF) del sistema y se

definen dos indicadores de calidad cuantitativos, conforme a la pauta de entrega.

Clasificación de RNF según Ian Sommerville

La taxonomía de Ian Sommerville clasifica los requisitos no funcionales en tres grandes

categorías:

Requisitos del Producto: especifican el comportamiento del producto. RNF-01
(Eficiencia de desempeño) entra en esta categoría, al determinar el tiempo máximo de
consulta y la reducción del esfuerzo operativo.
Requisitos Organizacionales: derivan de las políticas y procedimientos de la
organización del cliente. RNF-02 (Seguridad RBAC, trazabilidad y bitácora de auditoría)
entra en esta categoría, porque responde a la jerarquía institucional, la sensibilidad de la
información y los procesos de validación del DESIM.
Requisitos Externos: Derivan de factores externos al sistema y a la organización.
El cumplimiento obligatorio de la Ley N.º 21.180 sobre Transformación Digital del Estado
y la Ley N.º 19.628 de Protección de Datos constituyen requisitos externos de
cumplimiento legal.
Definición de Indicadores de Cumplimiento NFR

A continuación se especifican las fichas técnicas para los dos indicadores de

cumplimiento diseñados:

Indicador 1: Tiempo efectivo de consulta de antecedentes históricos

|Elemento|Descripción|
|---|---|
|**Nombre del Indicador**<br>|Tiempo efectivo de consulta de antecedentes<br>históricos(TECAH)|

<!-- Página 30 -->
|RNF Asociado|RNF-01: Eficiencia de desempeño en la<br>consulta de antecedentes históricos<br>(búsqueda por metadatos con autocompletado<br>y carga en menos de 2 minutos).|
|---|---|
|**Clasificación ISO 25010**<br> <br>|ISO/IEC 25010: Característica Eficiencia de<br>desempeño; subcaracterística<br>Comportamiento temporal. Equivalencia<br>ISO/IEC 9126: Eficiencia; comportamiento<br>temporal.|
|**Objetivo**<br>|Medir si el repositorio reduce<br>significativamente el esfuerzo operativo y el<br>tiempo de localización de resoluciones y<br>versiones históricas.|
|**Fórmula de cálculo**<br>|Tiempo de consulta = Hora de visualización de<br>ficha - Hora de inicio de la búsqueda (clic en<br>buscar).|
|**Unidad de medida**<br>|Segundos. Escala de razón.|
|**Criterios de Aceptación**<br> <br>|Cumple si el tiempo promedio de consulta es<br>menor o igual a 120 segundos y la ficha<br>histórica consolidada puede abrirse en un<br>máximo de 3 clics desde la búsqueda inicial.<br>Óptimo: menos de 60 segundosy 3 clics.|
|**Validación propuesta**<br> <br>|Pruebas de aceptación con usuarios reales<br>(Funcionarios DESIM), ejecutando 30<br>consultas aleatorias y registrando de forma<br>automatizada en el servidor el tiempo<br>transcurrido y clics realizados.|

|Elemento|Descripción|
|---|---|
|**Nombre del Indicador**<br>|Cumplimiento de control de acceso y<br>protección de fichas certificadas (CCAPF)|
|**RNF Asociado**<br>|RNF-02: Seguridad en el acceso, trazabilidad<br>e inmovilización de fichas de resolución.|
|**Clasificación ISO 25010**<br>|ISO/IEC 25010: Característica Seguridad;<br>subcaracterísticas Confidencialidad, Integridad<br>y Responsabilidad. Equivalencia ISO/IEC<br>9126: Funcionalidad; seguridad.|
|**Objetivo**<br>|Garantizar el bloqueo contra edición ordinaria<br>de toda ficha que posea estado de<br>'Certificada' y verificar la trazabilidad de los<br>cambios.|

<!-- Página 31 -->
|Fórmulas de cálculo|Tasa de accesos indebidos bloqueados = (N.º<br>de intentos no autorizados bloqueados / N.º<br>total de intentos no autorizados) x 100.<br>Tasa de fichas certificadas inmovilizadas =<br>(N.º de fichas certificadas bloqueadas contra<br>edición ordinaria / N.º total de fichas<br>certificadas) x 100.<br>Tasa de trazabilidad de cambios = (N.º de<br>cambios registrados en bitácora con autor,<br>fecha, hora y acción / N.º total de cambios<br>realizados) x 100.|
|---|---|
|**Unidad de medida**<br>|Porcentaje (0% - 100%). Escala de razón.|
|**Criterios de Aceptación**<br> <br>|El sistema debe lograr un cumplimiento<br>estricto del 100% en las tres tasas<br>especificadas. No se tolera ningún cambio no<br>registrado ni edición ordinaria en fichas<br>inmovilizadas.|
|**Validación propuesta**<br> <br>|Ejecución automatizada de pruebas de<br>autorización que intenten evadir el control<br>RBAC (por ejemplo, escribir en fichas<br>certificadas con credenciales de practicante).<br>Se verifica en base de datos y bitácora si los<br>intentos fueron bloqueados y registrados.|

### 4.3 Anexo C: Diseño de Interfaces Gráficas (UI Mockups)
A continuación se presentan las pantallas principales diseñadas para el prototipo
del Repositorio Digital DESIM, alineadas con los tres requerimientos funcionales:
consulta de memoria histórica, registro/actualización de fichas y
revisión/certificación por el Director DIDEHU.

Pantalla 1: Buscador y Panel Principal (Dashboard)

Esta interfaz web muestra el panel inicial al que accede el Funcionario DESIM o
Director DIDEHU. Cuenta con una barra de búsqueda por metadatos y
autocompletado, filtros rápidos indexados (postura de Chile, órgano, año, sesión
y sensibilidad) y una tabla central que lista resultados de resoluciones indicando
su estado de certificación.

<!-- Página 32 -->
![Imagen de la página 32](desim_md_assets/page_32_image_1.png)

Figura: Pantalla Principal y Buscador de Resoluciones - Repositorio Digital DESIM

Pantalla 2: Ficha Digital Inteligente (Formulario de Edición)

Esta pantalla ilustra el editor estructurado de la Ficha de Resolución. Los
campos se agrupan en tres secciones según la Matriz C/E/D: Constante, Estable
y Dinámica. El usuario autorizado puede guardar cambios o enviar la ficha a
revisión; la acción de certificación queda separada en la bandeja del Director
DIDEHU.

![Imagen de la página 32](desim_md_assets/page_32_image_2.png)

Figura: Formulario de Carga y Edición de Ficha Digital - Repositorio Digital DESIM

<!-- Página 33 -->
<!-- Página 34 -->
Pantalla 3: Bandeja de revisión y certificación del Director DIDEHU

Esta pantalla representa el flujo crítico del RF-03.

![Imagen de la página 34](desim_md_assets/page_34_image_1.png)

Figura: Bandeja de Revisión y Certificación - Repositorio Digital DESIM

### 4.4 Anexo D: Modelado de Procesos de Negocio (BPMN)

#### 4.4.1 Proceso de Negocio Crítico Identificado

El proceso crítico de negocio seleccionado es la Carga, Revisión y Certificación de
Ficha de Resolución en el Repositorio Web DESIM. Este proceso constituye el flujo
neurálgico del proyecto, ya que su propósito es resolver de manera directa la
problemática de la dispersión de información histórica del Consejo de Derechos
Humanos (CDH) de la ONU y la dependencia de la memoria individual de los
funcionarios del DESIM/MINREL.
A través de este flujo, se asegura la calidad, coherencia y soberanía del dato
diplomático antes de que este se consolide en la base histórica y analítica del
ministerio. El proceso define las actividades necesarias para que la información pase
por controles lógicos estructurados en el software, revisiones cualitativas de
sensibilidad política y, finalmente, un control de calidad y bloqueo definitivo por parte
de la Dirección de la DIDEHU.

#### 4.4.2 Descripción de Actores y Tareas Asociadas

Los actores del negocio que participan en este proceso, junto con las tareas de las
que son responsables, se detallan a continuación. Siguiendo las buenas prácticas de
modelado BPMN, no se incluye un carril independiente para el sistema de
información, ya que este no constituye un participante de negocio autónomo; en su
lugar, sus automatizaciones se representan directamente como tareas de servicio
dentro de los carriles de los actores que interactúan con ellas:
- Director DIDEHU (Dirección): Es el rol jerárquico de máxima autoridad y garante de
la integridad de los datos. Sus tareas principales incluyen la revisión sustantiva de la
ficha completa y la validación final. Es el único perfil habilitado para certificar una

<!-- Página 35 -->
resolución, lo que gatilla la inmovilización automática de la ficha por parte del sistema,
bloqueando su edición futura.
- Funcionario DESIM (Analista/Operador): Es el perfil operativo central. Sus tareas
son planificar el trabajo (asignar tareas de carga al personal de apoyo), iniciar el
proceso autenticándose mediante RBAC, verificar la consistencia del registro de
resolución realizado por los practicantes, y enriquecer la ficha en resoluciones de alta
sensibilidad política completando las secciones cualitativas de observaciones y
diálogo de negociación. Asimismo, se encarga de solicitar la validación formal (lo que
gatilla el envío de notificaciones automáticas) y aplicar correcciones si la ficha es
rechazada por Dirección.
- Practicante (ACADE o Pregrado): Actúa como rol de soporte para mitigar la carga de
migración documental. Sus tareas son recibir las asignaciones de carga, completar el
formulario de registro de la resolución (ingresando datos constantes, estables y
dinámicos en una sola actividad), y marcar sus tareas como completadas en el
tablero colaborativo.

#### 4.4.3 Elementos del Diagrama de Procesos (BPMN)

Para la versión corregida del modelado del proceso de negocio bajo el estándar
BPMN 2.0, se han definido y clasificado los siguientes elementos estructurales:

##### 4.4.3.1 Identificación de los Roles (Swimlanes)

El proceso se divide horizontalmente en tres carriles (Lanes) que representan a los
participantes humanos del negocio. Las tareas automáticas de software se
insertan en los carriles correspondientes a los actores que las originan o reciben
su output:
- Director DIDEHU: Representa la banda de control, revisión sustantiva de la
postura de Estado y validación final.
- Funcionario DESIM: Agrupa las tareas de gestión intermedia, control de carga
básica, redacción de información táctica sensible y administración de tareas del
equipo.
- Practicante (ACADE/Pregrado): Concentra las actividades de digitación,
migración de datos básicos constantes y dinámicos, y reporte de avance en tareas
asignadas.

##### 4.4.3.2 Actividades, Tipo y Subactividades

|Actividad /<br>Subactividad|Carril (Lane)|Tipo de Tarea|Descripción /<br>Ejecución|
|---|---|---|---|
|Validar Acceso y Rol<br>(RBAC)|Funcionario DESIM|Servicio (Automático)|El sistema verifica las<br>credenciales de manera<br>transparente al iniciar<br>sesión.|
|Asignar Tarea de Carga|Funcionario DESIM|Usuario<br>(Semiautomático)|El funcionario DESIM<br>define qué resolución<br>requiere carga y la<br>asigna nominalmente.|
|Recibir Tarea de Carga|Practicante|Usuario<br>(Manual/Sistema)|El practicante visualiza<br>en su dashboard de<br>inicio las resoluciones|

<!-- Página 36 -->
|Col1|Col2|Col3|que le han sido<br>asignadas.|
|---|---|---|---|
|Completar Registro de<br>Resolución|Practicante|Usuario (Manual)|El practicante ingresa la<br>totalidad de los datos<br>constantes, estables y<br>dinámicos en el<br>formulario de la Ficha<br>Digital.|
|Marcar Tarea como<br>Completada|Practicante|Usuario (Sistema)|El practicante actualiza<br>el estado de la<br>asignación a 'Terminado'<br>en el tablero.|
|Verificar Registro de<br>Resolución|Funcionario DESIM|Usuario (Manual)|El funcionario DESIM<br>audita visualmente la<br>información cargada por<br>el practicante.|
|Completar<br>Observaciones y Diálogo|Funcionario DESIM|Usuario (Manual)|El funcionario redacta la<br>información cualitativa<br>crítica de la negociación<br>diplomática.|
|Solicitar Validación|Funcionario DESIM|Usuario (Sistema)|El funcionario presiona<br>el botón para enviar la<br>ficha para la revisión de<br>la jefatura.|
|Enviar Notificación a<br>Dirección|Funcionario DESIM|Servicio (Automático)|El sistema envía una<br>alerta de correo<br>automática indicando la<br>validación pendiente.|
|Revisar Ficha Completa|Director DIDEHU|Usuario (Manual)|La Directora visualiza la<br>ficha consolidada y<br>evalúa su coherencia<br>histórica.|
|Corregir Registro|Funcionario DESIM|Usuario (Manual)|En caso de rechazo, el<br>funcionario realiza las<br>correcciones solicitadas<br>por Dirección.|
|Certificar e Inmovilizar<br>Ficha|Director DIDEHU|Usuario (Sistema)|La Directora aplica la<br>aprobación final,<br>firmando digitalmente la<br>resolución.|
|Inmovilizar Edición|Funcionario DESIM|Servicio (Automático)|El sistema cambia el<br>estado del registro a<br>'Certificado' y bloquea<br>los permisos de<br>escritura.|

<!-- Página 37 -->
##### 4.4.3.3 Decisiones al Interior del Proceso (Gateways)

Se utilizan compuertas exclusivas (Exclusive Gateways) en los carriles
correspondientes para guiar el flujo en base a criterios de negocio:
- ¿Alta Sensibilidad? (Gateway Exclusivo - Carril Funcionario): Clasifica el nivel de
sensibilidad política de la resolución. Si es sensible (Camino SÍ), desvía el flujo
para completar observaciones cualitativas y el diálogo estratégico de negociación.
Si no es sensible (Camino NO), pasa directo a la solicitud de validación.
- ¿Ficha Aprobada? (Gateway Exclusivo - Carril Director): Controla la decisión del
Director DIDEHU. Si la ficha cumple los estándares (Camino SÍ), avanza hacia la
certificación e inmovilización. Si presenta inconsistencias (Camino NO), desvía el
flujo al carril del Funcionario DESIM para su corrección.

##### 4.4.3.4 Eventos al Interior del Proceso

- Evento de Inicio (Start Event - Círculo Simple - Carril Funcionario):
Recepción de una nueva resolución aprobada por el CDH de la ONU o la
planificación de una próxima sesión, gatillando la necesidad de actualizar
la memoria histórica institucional.

- Evento Intermedio de Mensaje (Intermediate Message Event - Círculo
Doble con Sobre - Carriles Funcionario/Director): Representa la
notificación automática enviada al Director que indica una validación
pendiente, y la alerta de rechazo hacia el funcionario para su corrección.

- Evento de Fin (End Event - Círculo de Borde Grueso - Carril
Funcionario): Ficha de resolución debidamente certificada e inmovilizada
en la base de datos histórica. La información queda oficialmente
resguardada y disponible para análisis de inteligencia institucional en
Looker Studio.

#### 4.4.4 Representación Gráfica del Proceso (BPMN 2.0)

Como representación visual y entregable gráfico del modelado del proceso de
negocio, se adjunta el archivo de imagen:

![Imagen de la página 37](desim_md_assets/page_37_image_1.jpeg)
