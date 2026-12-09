# Requirements source audit

| Source | Authority | Observed status |
|---|---|---|
| `ENTREGA PSMR-SRS-1.2 (1).pdf`, 25/09/2026 | Functional authority | Absent in checkout and inspected branch tips; no extraction, diagram review or Annex C validation possible |
| Official Avance 02 rubric | Evaluation authority | Absent from those sources; thresholds in planning are attributed to the brief only |
| `docs/Sistema_de_Gestion_de_Memoria_Institucional_DESIM_V3.md` | Historical | July 3 revision; annex lists eight UC, not the final 24. Historical UC02 is historical lookup (body p.21), not current CU-02 account administration |
| `docs/Fortaleciendo_Postura_Internacional_Chile_DDHH_Aliante.md` | Historical context | Degree project, not the Avance 02 rubric |
| `docs/prototype-demonstration-checklist.md` and `assets/figma-beta/README.md` | Prototype references | Screens/checklists are not executable proof. CSS/layout and graphics are presentation references only |

At baseline `54d67ca`, `app.js` uses browser persistence, visual session/role changes and simulated workflows. No independent backend, relational migrations, automated application suites or Sonar project was present. The old overview diagram (`docs/desim_md_assets/page_19_image_1.png`) and review BPMN (`page_37_image_1.jpeg`) cannot establish September behavior.

To unblock: supply local access to both original documents, verify revision and pagination, compare extracted tables and diagrams to rendered pages and reconcile Annex C before editing the matrix. Keep source documents private unless their publication is explicitly authorized.
