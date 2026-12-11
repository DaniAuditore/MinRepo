# Unit coverage baseline (infrastructure only)

| Runtime / command | Lines | Branches | Report | Exit |
|---|---:|---:|---|---:|
| Python: README unit-only coverage command, 11 passed | 13/13 (100%) | 0 instrumented; percentage not applicable | `backend/coverage.xml`, source `backend/app` | 0 |
| Frontend: `npm run coverage`, 5 passed | 17/20 (85%) | 10/14 (71.42% as reported) | `frontend/coverage/lcov.info` | 0 |

The frontend bootstrap is included in the denominator. Vitest also reported 22/26 statements, not 22/26 lines. The frontend branch result is **below the 80% internal target**. These are not business coverage, Sonar new-code coverage, or a Quality Gate. No integration test or Gherkin scenario contributed to these figures.
