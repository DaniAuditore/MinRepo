# How progress is measured

The brief and the historical source inventory record these thresholds. F10 verified the delivered SRS and did not locate the private rubric original on this checkout. The interpretation of evaluation thresholds remains subject to that original.

| Measure | Required according to brief | Internal target |
|---|---|---|
| Business cases | ≥40% of 24; TDD and executable BDD for each complete case | Traceable integration per implemented CU |
| Unit coverage | ≥70%; report line and branch measurements | ≥85% lines, ≥80% branches |
| Integration | At least 1–2 suites | Zero failed tests before integration |
| Sonar new code | Coverage ≥70%; duplication ≤3%; no Blocker/Critical bugs or vulnerabilities | Gate passed; A reliability/security/maintainability |
| Other | Reproducible repo, PDF ≤30 pages, video ≤5 min | Zero lint/type errors |

Use unit tests **alone** for unit coverage. Report statements covered/total and branches covered/total separately; a combined percentage is not the line percentage. Map modules from the per-file coverage tables. Keep Python XML and frontend LCOV separate from JUnit execution results. Do not exclude authorization, HTTP adapters, difficult paths or uncovered code. Migration scripts and build/test tooling are not application source: verify them via integration/build instead.

Track separately: complete CU/24, CU with executable business BDD/24, automated business scenarios/identified scenarios, passing/executed scenarios and code coverage. Zero known scenarios is **not measurable**, not 100% success. Infrastructure scenarios carry no CU credit.

Sonar: use project `PSMR` and a documented **previous version** new-code definition. Record the first successfully analyzed baseline revision/version, then advance the project version for the next delivery, not each commit. Keep the default gate or a stricter approved one. Record total and new-code measures separately, including any small-change exemption, and compare actual measures against the rubric even if the gate passes. For multi-quality mode preserve native issue impact and quality (reliability/security/maintainability); do not silently translate a rating into an issue count. Record the active mode, severity mapping and raw counts when a server is available.
