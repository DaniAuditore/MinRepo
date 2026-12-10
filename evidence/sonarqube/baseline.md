# Local SonarQube baseline — PSMR 0.1.0

**Gate: PASSED**, measured against revision `afd9cea6de55c92eaa6d7be3ed6ddb1d0b83bbbb`. This is the first project analysis, not proof of subsequent new-code coverage.

| Check | Actual observation |
|---|---|
| Server | Community Build `26.12.0.136340`, system status `UP`, dashboard HTTP 200 |
| Scanner | Image pinned in `compose.yaml`, CLI `8.5.0.16571`; `docker compose --profile quality run --rm --no-deps scanner` succeeded, exit 0 |
| Python | Cobertura sensor parsed `/usr/src/backend/coverage.xml` |
| TypeScript | JS/TS coverage sensor analyzed `/usr/src/frontend/coverage/lcov.info` |
| Server readback | `api/qualitygates/project_status`: `OK`, `ignoredConditions=false` |
| Baseline | `PREVIOUS_VERSION`; project version `0.1.0`. No `new_coverage` or `new_duplicated_lines_density` value returned |

`api/measures/component` reported **111 ncloc**, **85.1% coverage**, **90.9% line coverage**, **71.4% branch coverage** and **0.0% duplicated lines** for the overall project. Standard measures: 0 bugs, 0 vulnerabilities, 0 Blocker issues, 0 Critical issues; `reliability_rating`, `security_rating`, `sqale_rating` each `1.0` (A). These are static analysis findings, not a security certification. Do not substitute overall values for new-code thresholds or for unit-only language reports.

The scanner warned about its overridden working directory, short-lived token and language-associated text-file scope. Both coverage sensors completed. The project was created on an isolated local server, not an institutional service. The project analysis token was revoked after use. No token, credential or raw scanner log is stored here.
