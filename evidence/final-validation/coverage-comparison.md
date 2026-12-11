# Cobertura y regresión: F10 → F11

F10 histórico: `ddc7977`; referencia reproducida en `4c14e19` para unitarias. F11 medido localmente el 11/12/2026 en `36a965bd440147876713c952db21df925fe08481`. Sonar usa denominadores propios; los porcentajes de lenguaje se generan sólo con unitarias.

| Medida | F10 | F11 | Meta interna |
|---|---:|---:|---|
| Unitarias backend | 139 | 162 | — |
| Integración PostgreSQL | 70 | 72 | 0 fallos |
| BDD | 29 | 29 | 0 fallos |
| Unitarias frontend | 40 | 46 | — |
| Total | 278 | 309 | 0 fallos y 0 omitidas |
| Backend líneas / ramas | 82,63 / 75,00 % | 85,05 / 80,91 % (1565/1840, 301/372) | Cumplida |
| Frontend líneas / ramas | 91,72 / 78,07 % | 91,65 / 78,95 % (549/599, 334/423; redondeo Vitest) | Líneas sí; ramas no |
| Trazabilidad backend líneas / ramas | 60,78 / 26,19 % | 86,54 / 76,19 % (135/156, 32/42) | Cumplida |
| Sonar cobertura global / nueva | 82,4 / 82,5 % | 84,5 / 84,5 % | 85 % nueva: pendiente |
| Sonar duplicación nueva | 0,30935 % | 0,30468 % | ≤ 3 % |
| Gate y hallazgos | Aprobado; 0 | Aprobado; 0 | Cumplida |

Se reforzaron decisiones y el adaptador de trazabilidad; las consultas que dependen de orden, locks, índices, límites y semántica SQL se validan en PostgreSQL. El repositorio SQL permanece en el denominador unitario.
