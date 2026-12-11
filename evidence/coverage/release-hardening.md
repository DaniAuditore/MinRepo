# F10 — cobertura exclusivamente unitaria

Revisión funcional `ddc7977`. Backend: 139 pruebas aprobadas, 82,63 % de líneas (1.518/1.837) y 75,00 % de ramas (279/372). Frontend: 40 pruebas aprobadas, 91,72 % de líneas (532/580) y 78,07 % de ramas (317/406).

La comparación histórica de alcance equivalente usa [recovery](recovery.md). Identidad, permisos de edición, auditoría de tareas y recuperación de la interfaz ante conflictos explican la mejora. Las operaciones de SQL y los bloqueos se comprueban en integración. Los porcentajes de abajo se calculan por módulo sumando contadores de archivos. Los informes de Sonar aplican su propio denominador.

```sh
uv run --project backend --locked pytest backend/tests/unit --cov=backend/app --cov-config=backend/pyproject.toml --cov-branch --cov-report=term-missing --cov-report=xml:backend/coverage.xml --junitxml=backend/reports/unit.xml
uv run --project backend --locked coverage json --rcfile=backend/pyproject.toml -o backend/reports/coverage.json
npm --prefix frontend run coverage
```

## Backend por módulo

| Módulo | Líneas | Ramas |
|---|---:|---:|
| `app raíz` | 41/42 · 97,62 % | 0/0 · — |
| `cdh_sessions` | 196/222 · 88,29 % | 42/46 · 91,30 % |
| `core` | 86/99 · 86,87 % | 2/6 · 33,33 % |
| `identity` | 177/227 · 77,97 % | 24/32 · 75,00 % |
| `records` | 708/816 · 86,76 % | 148/176 · 84,09 % |
| `tasks` | 217/278 · 78,06 % | 52/70 · 74,29 % |
| `traceability` | 93/153 · 60,78 % | 11/42 · 26,19 % |

## Frontend por módulo

| Módulo | Líneas | Ramas |
|---|---:|---:|
| `src raíz` | 0/3 · 0,00 % | 0/2 · 0,00 % |
| `api` | 44/44 · 100,00 % | 39/41 · 95,12 % |
| `app` | 18/18 · 100,00 % | 16/18 · 88,89 % |
| `features/identity` | 64/75 · 85,33 % | 25/42 · 59,52 % |
| `features/records` | 201/206 · 97,57 % | 80/98 · 81,63 % |
| `features/sessions` | 46/50 · 92,00 % | 35/41 · 85,37 % |
| `features/shared` | 24/25 · 96,00 % | 16/18 · 88,89 % |
| `features/tasks` | 93/111 · 83,78 % | 72/98 · 73,47 % |
| `features/traceability` | 42/48 · 87,50 % | 34/48 · 70,83 % |

## Backend por archivo

Las ramas se indican con línea de origen y destino. «salida» indica el retorno del bloque.

| Archivo | Líneas | Ramas | Líneas sin cubrir | Ramas sin cubrir |
|---|---:|---:|---|---|
| `__init__.py` | 0/0 | 0/0 | — | — |
| `account_lifecycle.py` | 10/11 | 0/0 | 18 | — |
| `cdh_sessions/__init__.py` | 0/0 | 0/0 | — | — |
| `cdh_sessions/api.py` | 55/60 | 0/0 | 28–31, 35 | — |
| `cdh_sessions/domain.py` | 81/81 | 32/32 | — | — |
| `cdh_sessions/repository.py` | 21/42 | 0/4 | 19, 34, 37, 42, 54–61, 64–65, 68, 76, 80, 83, 92, 99, 102 | 58→59, 58→60, 60→61, 60→64 |
| `cdh_sessions/service.py` | 39/39 | 10/10 | — | — |
| `core/__init__.py` | 0/0 | 0/0 | — | — |
| `core/actor.py` | 25/33 | 2/6 | 31–33, 42–43, 45–47 | 31→32, 31→33, 45→46, 45→47 |
| `core/audit.py` | 15/16 | 0/0 | 31 | — |
| `core/database.py` | 8/10 | 0/0 | 13, 18 | — |
| `core/errors.py` | 33/33 | 0/0 | — | — |
| `core/sql_actor.py` | 5/7 | 0/0 | 15–16 | — |
| `identity/api.py` | 23/40 | 0/0 | 26–27, 30, 33–34, 39–42, 47–51, 56–57, 62 | — |
| `identity/browser.py` | 16/20 | 3/6 | 13–14, 20, 38 | 14→salida, 14→20, 36→38 |
| `identity/credentials.py` | 24/24 | 2/2 | — | — |
| `identity/input.py` | 18/19 | 1/2 | 31 | 29→31 |
| `identity/service.py` | 72/80 | 18/20 | 20–24, 27–28, 38 | 22→23, 22→24 |
| `identity/store.py` | 24/44 | 0/2 | 22, 28–29, 35, 41, 51, 55, 58, 62, 69, 78–79, 84–86, 90, 99, 108, 118, 123 | 84→85, 84→86 |
| `main.py` | 31/31 | 0/0 | — | — |
| `records/__init__.py` | 0/0 | 0/0 | — | — |
| `records/api.py` | 150/155 | 4/4 | 34–37, 41 | — |
| `records/domain.py` | 161/161 | 24/24 | — | — |
| `records/repository.py` | 36/109 | 0/18 | 35, 51, 54, 57, 60, 63, 68, 73, 77, 80, 93, 102–106, 109, 113, 116, 120, 125, 133, 141, 147, 155, 160, 168–170, 181, 199, 205, 210, 222, 233, 243, 248, 257–259, 266, 271, 277–284, 291, 303, 312, 329, 335–336, 339–340, 343, 350–354, 359–361, 368, 373–377 | 102→103, 102→104, 257→258, 257→259, 277→278, 277→279, 282→283, 282→291, 291→303, 291→312, 329→335, 329→336, 350→351, 350→352, 359→360, 359→361, 374→375, 374→377 |
| `records/service.py` | 219/227 | 86/92 | 196, 359, 362, 458–460, 463, 502 | 195→196, 358→359, 361→362, 457→458, 462→463, 500→502 |
| `records/version_api.py` | 46/53 | 0/0 | 25–26, 68, 77–78, 89, 94 | — |
| `records/version_content.py` | 18/20 | 12/16 | 31–32 | 15→26, 30→31, 31→26, 31→32 |
| `records/version_service.py` | 55/55 | 22/22 | — | — |
| `records/version_store.py` | 23/36 | 0/0 | 28–29, 38, 49, 59, 65, 69, 77, 81–82, 86, 90, 99 | — |
| `tasks/api.py` | 61/87 | 0/8 | 29–31, 33–37, 39, 100, 107–108, 114–116, 121, 128–130, 132, 144, 151–153, 160, 171 | 30→31, 30→33, 35→36, 35→37, 114→115, 114→116, 151→152, 151→153 |
| `tasks/domain.py` | 49/49 | 12/12 | — | — |
| `tasks/repository.py` | 15/44 | 0/6 | 14, 28, 32, 40, 44–45, 53, 59, 71, 79, 83–84, 90–93, 95–98, 107, 115, 119, 127, 131, 139, 143, 155–156 | 83→84, 83→90, 90→91, 90→95, 155→salida, 155→156 |
| `tasks/service.py` | 92/98 | 40/44 | 52, 104–105, 114, 183, 200 | 51→52, 77→82, 182→183, 199→200 |
| `traceability/api.py` | 21/34 | 0/2 | 27, 29–33, 35, 51–53, 68–70 | 31→32, 31→33 |
| `traceability/projection.py` | 14/17 | 3/6 | 72–73, 80 | 70→72, 72→73, 72→80 |
| `traceability/repository.py` | 36/57 | 0/10 | 55–57, 65–71, 74–77, 88, 92, 96–98, 107, 114 | 57→65, 57→68, 65→57, 65→66, 68→69, 68→76, 70→71, 70→75, 96→97, 96→98 |
| `traceability/service.py` | 22/45 | 8/24 | 29–31, 37–38, 43, 46–49, 52–61, 64–65, 75 | 37→38, 37→57, 43→46, 43→47, 47→48, 47→49, 53→54, 53→55, 55→56, 55→65, 57→58, 57→59, 59→60, 59→61, 61→64, 61→65 |

## Frontend por archivo

Las ramas se indican con la línea y el índice de rama LCOV.

| Archivo | Líneas | Ramas | Líneas sin cubrir | Ramas sin cubrir |
|---|---:|---:|---|---|
| `main.tsx` | 0/3 | 0/2 | 4–6 | 5.0, 5.1 |
| `api/health.ts` | 6/6 | 8/8 | — | — |
| `api/http.ts` | 26/26 | 31/33 | — | 32.1, 67.1 |
| `api/records.ts` | 12/12 | 0/0 | — | — |
| `app/App.tsx` | 18/18 | 16/18 | — | 29.1, 31.1 |
| `features/identity/Accounts.tsx` | 32/39 | 11/22 | 22–25, 40–42 | 20.1, 22.0, 22.1, 24.0, 24.1, 27.1, 41.0, 41.1, 60.0, 63.0, 71.1 |
| `features/identity/Identity.tsx` | 31/35 | 14/20 | 39, 52–54 | 18.1, 20.0, 22.1, 53.0, 53.1, 63.1 |
| `features/identity/account.ts` | 1/1 | 0/0 | — | — |
| `features/records/RequestsView.tsx` | 71/72 | 31/34 | 79 | 35.1, 51.0, 119.1 |
| `features/records/ResolutionsView.tsx` | 53/54 | 13/16 | 65 | 35.1, 116.1, 127.0 |
| `features/records/VersionEditor.tsx` | 77/80 | 36/48 | 24, 106, 154 | 23.1, 24.0, 24.1, 39.1, 43.0, 47.1, 104.1, 106.0, 106.1, 153.1, 154.0, 154.1 |
| `features/sessions/SessionsView.tsx` | 46/50 | 35/41 | 34, 63–64, 121 | 33.1, 34.0, 34.1, 82.1, 121.0, 121.1 |
| `features/shared/forms.tsx` | 24/25 | 16/18 | 52 | 52.0, 52.1 |
| `features/tasks/AssignmentForm.tsx` | 35/49 | 12/29 | 27, 34–38, 46–47, 68–69, 91–92, 96, 100 | 25.1, 27.0, 27.1, 28.1, 33.1, 33.1, 33.2, 36.0, 36.1, 37.0, 37.1, 41.1, 45.0, 45.1, 88.1, 99.1, 109.1 |
| `features/tasks/TasksView.tsx` | 58/62 | 60/69 | 47, 60, 160, 172 | 46.1, 47.0, 47.1, 69.3, 94.0, 104.1, 126.1, 138.1, 142.1 |
| `features/traceability/TraceView.tsx` | 42/48 | 34/48 | 65, 69, 86–88, 121 | 26.0, 39.1, 64.1, 65.0, 65.1, 68.1, 69.0, 69.1, 79.1, 82.1, 99.0, 107.1, 149.1, 152.1 |
