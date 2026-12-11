# Requirements source audit

| Source | Authority | Observed status |
|---|---|---|
| `ENTREGA PSMR-SRS-1.2 (1).pdf`, 25/09/2026 | Functional authority | Local original, revision 1.2 (p. 2), 99 physical pages, 24 CU. SHA-256 `7105ea0d023ecb34312a588ef301154efc7ecda2970aa199cc1b04fa3251eb05` |
| `Avance_02_Proyecto_Semestral.md` | Evaluation authority supplied in the workspace | Local rubric: at least 40% of CU, executable BDD and TDD evidence, at least 70% unit coverage, integration and Sonar results. No separate revision/date stated. SHA-256 `5c16aa7644466dc7b028bdc5b66d3363888d7ee31443ab287dc7088d67c814a3` |
| `docs/Sistema_de_Gestion_de_Memoria_Institucional_DESIM_V3.md` | Historical | July 3 revision; annex lists eight UC, not the final 24. Historical UC02 is historical lookup (body p.21), not current CU-02 account administration |
| `docs/Fortaleciendo_Postura_Internacional_Chile_DDHH_Aliante.md` | Historical context | Degree project, not the Avance 02 rubric |
| `docs/prototype-demonstration-checklist.md` and `assets/figma-beta/README.md` | Prototype references | Screens/checklists are not executable proof. CSS/layout and graphics are presentation references only |

At baseline `54d67ca`, `app.js` uses browser persistence, visual session/role changes and simulated workflows. No independent backend, relational migrations, automated application suites or Sonar project was present. The old overview diagram (`docs/desim_md_assets/page_19_image_1.png`) and review BPMN (`page_37_image_1.jpeg`) cannot establish September behavior.

The absence recorded at F00 is historical. At F01 both originals were available locally under this directory and ignored by Git. Recheck with `Get-FileHash` and compare physical page numbers with the [matrix](../traceability/avance-02.md). The SRS distinguishes design from formal validation (pp. 2, 98); neither its examples nor this reconciliation are executed tests.

At F10 the supplied SRS matched the inventoried SHA-256 and page count. The rubric original was unavailable in the checked workspace and attachment set. The evaluation thresholds cited by the report have historical evidence from the initial rubric reconciliation and the team handoff. The SRS and rubric originals remain private.
