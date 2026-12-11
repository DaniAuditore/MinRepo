# Domain constraints to validate before implementation

**Status:** F00 implemented none of these rules. The delivered SRS is now available; see the [source-linked matrix](../traceability/avance-02.md). Enforce a rule only where the required object and state exist. Missing authorization facts must not grant access.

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

F01 boundaries (SRS §§2.3–2.5, pp. 7–9; RF-01/02 p. 10; RN-13 p. 21; RNF-05 p. 23; CU-01/02 pp. 29–30; CU-23 p. 51; D.6 pp. 91–92):

- Dirección and Funcionario may consult all sensitivities; ACADE low/medium; Pregrado only low with authorized assignment. Consultation is not write permission. Even Dirección needs an active compatible task and Editable state to edit. Do not implement resolution or task endpoints in F01.
- Only Dirección administers accounts. Protect the last **active** Dirección, not all self-deactivations. Preserve identity and prior authorship. Revoking access is not a substitute for task suspension.
- Business audit identifies actor, time, action, object identity and required reason, without credentials. An unsuccessful transaction must not produce a success event. Future object-history access uses current permissions.
