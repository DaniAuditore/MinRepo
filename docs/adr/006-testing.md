# 006 — Separate proof of behavior from coverage

**Context:** assessment requires verifiable TDD, executable Spanish BDD and independently measured unit coverage.

**Decision:** commit an observed behavioral RED before GREEN; keep unit, integration and BDD independently runnable. Execute HTTP and database integration against real boundaries, not mocks of business rules. Export unit-only XML and LCOV.

**Alternative:** one aggregate suite/coverage number is cheaper to report but conceals integration-only execution. Retrospective scenarios cannot establish test-first history.

**Consequence:** preserve small sanitized evidence by revision. Use CI for deterministic checks and local Sonar for analysis; missing reports, skipped DB tests and an unavailable gate stay visible.
