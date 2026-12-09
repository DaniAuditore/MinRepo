# Domain constraints to validate before implementation

**Status:** design inputs explicitly named in the phase brief, **not** an extraction of the missing SRS. No rule in this table is implemented by Phase 00. Do not fill in the access matrix, transitions or edge cases by inference.

| Concern | Boundary to preserve |
|---|---|
| Access | Dirección, Funcionario, ACADE, Pregrado. Evaluate low/medium/high sensitivity, role, object assignment and active account on every operation. A role shown on screen grants nothing. |
| Accounts | Protect the last active Dirección; logout/deactivation revokes server sessions. Deactivation suspends tasks, not authorship or history. |
| Intake | Classification precedes creation. Direct entry is restricted to Dirección; verify its classification obligations in the SRS. |
| Identity | A resolution, a period version and a content revision are distinct. Enforce one version per resolution/year/session in PostgreSQL. |
| Edits | Editable, Pendiente de Validación, Certificada. Editing needs a compatible active task. Compare expected revision on write. Reject duplicates and enforce idempotency where required. Preserve earlier certificates. |
| Content | Dirección administers the tag catalog. Adoption and voting fields have conditional rules: obtain their actual predicates from the SRS. |
| Tasks | Preserve intern assignment and supervision; task closure is not certification. |
| Visibility | Global audit is restricted to Dirección. Object history uses **current** object permissions. CU-16 counts authorized certified content, not all rows. |
| Integrity | Use timezone-aware timestamps, database constraints and atomic mutation/audit. Plan for historical correction without overwriting certified evidence. |

Before F01, extract authoritative alternatives, denial behavior, transitions, actor/object matrix and audit fields with body/diagram references. Missing details are unknown, not implementation defaults.
