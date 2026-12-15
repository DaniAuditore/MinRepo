# Foro 07 · Calidad de MinRepo

[Informe PDF](Informe_SonarQube_MinRepo.pdf) · [Informe Word editable](Informe_SonarQube_MinRepo.docx) · [Fuente común](informe.md) · [Hallazgos](hallazgos.md) · [Comparación](comparacion_metricas.md) · [Auditoría](auditoria_final.md) · [Matriz](matriz_cumplimiento.md) · [Manifiesto](evidencias/manifiesto.json)

## Entorno

Ejecute desde la raíz de MinRepo, en PowerShell. Se utilizaron Python 3.12.13, Node 24.14.1 y npm 11.11.0, más uv para instalar el backend desde su lockfile. Los scripts usan ambos lockfiles y el Compose del repositorio, que fija PostgreSQL 17.12, SonarQube Community Build 26.12.0.136340 y la imagen del scanner. El binario OCI informó SonarScanner CLI 8.5.0.16571.

Verifique `node --version` y `npm.cmd --version` desde la misma terminal. Para una instalación local de npm, el script de pruebas admite `--npm-cli RUTA/npm-cli.js` y usa el ejecutable `node` del `PATH`.

1. Copie `.env.example` a `.env.foro`. Sustituya las tres contraseñas de ejemplo por valores distintos y aleatorios y actualice las URL del mismo archivo. Mantenga libre el puerto loopback 9000 para SonarQube y el 55432 para PostgreSQL de pruebas.
2. Inicie exclusivamente SonarQube y PostgreSQL de pruebas.

   ```powershell
   docker compose --env-file .env.foro -p minrepo-foro --profile quality --profile test up -d --wait sonar test-db
   Invoke-RestMethod http://127.0.0.1:9000/api/system/status
   ```

3. Cuando `status` sea `UP`, entre a la [instancia local](http://127.0.0.1:9000), cambie la contraseña inicial y seleccione **Administration → Configuration → General settings → Mode → Standard Experience → Save**. Genere un token local con permisos para crear y analizar el proyecto y consultar sus resultados. Cárguelo sólo en el proceso.

   ```powershell
   $env:SONAR_TOKEN = [Net.NetworkCredential]::new('', (Read-Host 'Token local de SonarQube' -AsSecureString)).Password
   $sonar = 'http://127.0.0.1:9000'
   $headers = @{ Authorization = 'Bearer ' + $env:SONAR_TOKEN }
   Invoke-RestMethod -Method Post -Uri "$sonar/api/projects/create" -Headers $headers -Body @{
       project='PSMR-FORO'; name='MinRepo - Foro 07'; mainBranch='main'; visibility='private'
       newCodeDefinitionType='NUMBER_OF_DAYS'; newCodeDefinitionValue='30'
   }
   foreach ($language in 'py', 'ts', 'css') {
       Invoke-RestMethod -Method Post -Uri "$sonar/api/qualityprofiles/add_project" -Headers $headers -Body @{
           project='PSMR-FORO'; language=$language; qualityProfile='Sonar way comprehensive'
       }
   }
   ```

   Se conserva el gate incorporado **Sonar way**. La creación fija 30 días de código nuevo para la rama `main`. La consulta con `branch=main` devuelve `NUMBER_OF_DAYS`; la consulta del proyecto sin rama devuelve el valor heredado `PREVIOUS_VERSION`. Las métricas de la tabla principal son globales. Consulte [la referencia de modo](https://docs.sonarsource.com/sonarqube-community-build/instance-administration/analysis-functions/instance-mode/standard-experience) y el [Web API de la instancia](http://127.0.0.1:9000/web_api).

## Repetir la comparación

Use dos checkouts limpios con la revisión indicada en cada `evidencias/<fase>/ejecucion.json`. Para la línea base, cree un clon completo con `git clone --no-hardlinks . ../MinRepo-linea-base` y `git -C ../MinRepo-linea-base switch --detach 98c071c2ff4030bb8e150baecbad90acbc462377`. Copie allí el directorio `scripts/` de esta rama y su `.env.foro`. El clon completo permite al scanner acceder a los datos SCM dentro del montaje de Docker. Use un directorio de salida nuevo por medición. El primer análisis debe realizarse antes del posterior en el proyecto `PSMR-FORO` recién creado. El escáner comprueba que los archivos de código y pruebas coincidan con la revisión confirmada en Git.

En cada checkout instale dependencias, cargue la URL de prueba y ejecute las suites y el scanner.

```powershell
uv sync --project backend --locked --python 3.12.13
npm.cmd --prefix frontend ci
$config = ConvertFrom-StringData (Get-Content -Raw .env.foro)
$env:TEST_DATABASE_URL = $config.TEST_DATABASE_URL
$salida = '../reproduccion-inicial'
./backend/.venv/Scripts/python.exe -X utf8 scripts/pruebas-sonar.py $salida
python -X utf8 scripts/analizar-sonar.py $salida
```

En la revisión corregida, use `../reproduccion-posterior` e indique los IDs **de su propia línea base** con `--issues ID_H01 ID_H02` al scanner. El script conserva logs, JUnit, cobertura, inventario de archivos, respuestas de la API y el éxito de Compute Engine. El script de comparación se ejecuta con las dos rutas de salida y los mismos IDs.

```powershell
python -X utf8 scripts/comparar-sonar.py ../reproduccion-inicial ../reproduccion-posterior --issues ID_H01 ID_H02
```

Vitest genera LCOV y el script convierte sólo los separadores de las rutas `SF:` a barras portables. Coverage.py genera XML con rutas relativas. SonarQube incluye las migraciones mantenidas en el alcance estático. La integración y BDD usan PostgreSQL y se registran por separado de la cobertura unitaria. Los archivos de pruebas se clasifican con las propiedades originales.

## Capturas, PDF, Word e integridad

Con Python, instale `playwright` y `markdown` en un entorno local. Ejecute `python -m playwright install chromium`. Mientras cada medición siga visible, ejecute `python scripts/capturar-sonar.py RUTA_DE_EVIDENCIA` y, para hallazgos, añada `--issues H01=ID_H01 H02=ID_H02 H03=ID_H03`. De forma manual, la interfaz del proyecto se encuentra en [dashboard](http://127.0.0.1:9000/dashboard?id=PSMR-FORO) y [hallazgos](http://127.0.0.1:9000/project/issues?id=PSMR-FORO).

Instale `pypandoc-binary==1.17` y `python-docx==1.2.0` en un entorno Python. Ejecute `python scripts/exportar-informe.py --docker` para componer el DOCX desde `informe.md` y exportar la misma maquetación a PDF con LibreOffice en la imagen fijada por digest. Para usar LibreOffice del equipo, ejecute el script con `soffice` disponible en el `PATH`.

Tras regenerar los documentos, ejecute `python scripts/manifiesto-sonar.py` para actualizar sus hashes. Compruebe ambos formatos y las evidencias versionadas con `python scripts/manifiesto-sonar.py --verify`. Los archivos de evidencia se conservan en Git sin normalización de finales de línea.

Al terminar, revoque el token temporal en **My Account → Security** y ejecute `Remove-Item Env:SONAR_TOKEN`. Si desea detener los servicios, use `docker compose --env-file .env.foro -p minrepo-foro --profile quality --profile test stop sonar sonar-db test-db`. Esto conserva los volúmenes de SonarQube.
