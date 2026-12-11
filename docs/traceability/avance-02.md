# Avance 02 — traceability against delivered revision 1.2

Source identity: [local inventory](../requirements/source-inventory.md). Page numbers use the delivered PDF. The CP ranges below are inclusive; see B.2 (pp. 82–85) for individual links. **F12 local acceptance: 43/43 scoped CP and 10/24 complete CU (41.67%); CU-16 remains partial.** See the [acceptance matrix with its F11 history](aceptacion-local-f11.md).

| RF (page) | CU (Annex A page) | Annex B cases (pages) | Priority | Scope / expected result | Execution |
|---|---|---|---|---|---|
| RF-01 (10) | CU-01 (29) | CP-01-01–03 (54) | High | Active account, current role; logout invalidates access; inactive/incorrect denied | Complete; [F01 evidence](../../evidence/tdd/f01-identity.md) |
| RF-02 (10) | CU-02 (30) | CP-02-01–04 (55) | High | Create/list, last active Dirección, denial, deactivation with history and suspension | Complete; CP-02-04 exercised with actual version edits |
| RF-04 (11) | CU-04 (32) | CP-04-01–04 (57–58); RF-04.2 also CP-05-06 | High | Prior classification request | Complete; F02/F03 plus authenticated integration |
| RF-05 (12) | CU-05 (33) | CP-05-01–06 (58–60); CT-02 | High | Resolve request and prevent duplicate creation | Complete; F02/F03 plus authenticated integration |
| RF-06 (12) | CU-06 (34) | CP-06-01–03 (60) | High | Authorized direct creation | Complete; F02/F03 plus authenticated integration |
| RF-07 (12–13) | CU-07 (35) | CP-07-01–04 (61) | High | Unique period version | Complete; F02/F03 plus authenticated integration |
| RF-08 (13) | CU-08 (36) | CP-08-01–06 (62–63); RF-08.6 → CT-04 | High | Authorized revision-aware edits | Complete in F12; all six CP passed in executable BDD. CP-08-04/05 also preserve a persisted synthetic certification in PostgreSQL. [F12 evidence](../../evidence/f12/README.md). |
| RF-16 (16) | CU-16 (44) | CP-16-01–05 (71–72); RF-16.3 also CP-09-07 | Medium | CDH catalog and authorized distinct certified counts | Partial; CP-16-01–04 verified, CP-16-05 and CP-09-07 pending |
| RF-18 (17) | CU-18 (46) | CP-18-01–04 (73–74) | High | Assignment, supervision and progress | Complete; integration with sessions, unit policy and executable BDD |
| RF-19 (17–18) | CU-19 (47) | CP-19-01–05 (74–75) | High | Review and closure, distinct from certification | Complete; executable Annex C scenario and alternate-flow integration |
| RF-23 (19) | CU-23 (51) | CP-23-01–04 (79–80); RF-23.4 → CT-04/05 | High | Global audit restricted to Dirección; object history requires current access | Complete; CP-23-01–04, no functional deletion; full CT-04/05 deferred with certification |

La [matriz granular F10](aceptacion-f10.md) conserva su valoración histórica. F11 solo verificó una revisión ordinaria; F12 verifica un certificado sintético con relaciones de producción. CT-04 y CT-13 quedan parciales: falta comprobar el flujo de corrección y recertificación, envío y certificación con etiqueta, y estadísticas o filtros autorizados de certificados.

### Evidencia de identidad y cuentas

- RF-01.1/01.3 → CP-01-01: authenticate, read current role, close and deny reuse. RF-01.2 → CP-01-02 (inactive), CP-01-03 (incorrect credential). Annex C does not supply CU-01 glue.
- RF-02.1/02.2 → CP-02-01: active new account, valid role, creator/time and operational lookup. CP-02-03 checks a Funcionario at the service boundary and absence of an inserted account.
- RF-02.4 → CP-02-02, RN-13, Annex C `@CU02 @CP02_02` (p. 86): D1 alone active as Dirección, D2 inactive; after the attempted self-deactivation D1 is still active **and** still Dirección. Simultaneous deactivation is a separate technical test, not an official CT.
- RF-02.3 → CP-02-04: el cierre de F04 superó la instrucción histórica de mantener el caso parcial. `test_task_required_even_for_direction_and_deactivation_denies_save` comprueba revocación, suspensión, persistencia de autoría y rechazo del guardado con la sesión anterior.
- RNF-05 / PNF-03 (pp. 23, 85): test permissions at the service, not just screen visibility. D.6 (pp. 91–92): the authorized mutation and audit event commit together.

Annex B lists transversal tests separately (pp. 81–82); do not assign a CT to every CU. Annex C's CU-08 example is tagged `@CT01`, not the RF-08.6 CT. RF-18.4 cites CP-18-03 (self-assignment denial); the positive progress step is CP-18-01 step 4. Annex E sequences audit foundation before CU-23 delivery; Annex F distinguishes integrated service tests from UI paths. Neither proves tests passed. The denominator is 24; partial CU do not count.
