# 001 — One transactional backend

**Context:** the semester product must support content, tasks and audit without a second structural migration.

**Decision:** one API process organized by business responsibility; keep orchestration separate from framework and persistence. Add boundaries as behavior appears.

**Alternative:** separate services or CQRS introduce deployment and consistency costs without a demonstrated need. A single global script has the opposite problem: no enforceable boundaries.

**Consequence:** services can atomically change data and append audit events. Modules share a deployment; tests must guard their boundaries.
