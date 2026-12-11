# 007 — Session and account transaction boundaries

**Scope:** F01, extending [ADR 005](005-security.md). Proposed for implementation; this document does not claim working endpoints.

**Credentials and session lifetime.** Use individual identifiers and Argon2id password hashes, including a dummy hash verification for unknown identifiers. Return one generic authentication denial for inactive, unknown and incorrect credentials. On login mint a fresh 256-bit random token; only its SHA-256 digest is persisted. An absolute eight-hour lifetime starts at issue; there is no sliding renewal. At or after expiry, after logout, or with an inactive account, deny access. Reload account state and role from persistence on each protected request. Reject unknown/missing authorization facts by default.

**Browser boundary.** Use a host-only, HttpOnly, `Path=/`, SameSite=Lax cookie; Secure by default, explicitly disable only for loopback HTTP development. Every browser mutation, including login, logout and both account writes, must supply an exact configured trusted Origin and a required non-simple application request header. Reject missing, `null` and untrusted origins. No wildcard CORS or credentialed cross-origin clients. Do not persist session material in JS. Do not echo passwords, validation inputs, cookies or digests in errors, telemetry or business audit.

**Serialization.** Use one application-owned transaction per mutation at READ COMMITTED. Acquire locks in this order and retain them through commit:

1. For account lifecycle changes (including bootstrap), acquire the same transaction-scoped PostgreSQL advisory lock before deciding account state or counting active Dirección.
2. Lock all affected account rows in stable ID order, once for a self-target. An initial session digest lookup may locate an account; it is not authorization. Login locks the account and rechecks activity before issuing a session.
3. Lock affected session rows after accounts, including on logout. After any wait, use current state to check account activity, role, session ownership, revocation and expiry. Evaluate expiry using the actual time after the wait, **not** the transaction-start timestamp. Take the last-Dirección count in a fresh statement after the lifecycle lock. No role-update or physical-delete API.

Logout revokes only the presented session; deactivation revokes all target sessions. Only a successful commit may return success and issue or clear a cookie. A rejected or rolled-back transaction changes neither business state nor success audit.

**Data and audit.** Accounts have unique identifiers, constrained role and active state; sessions have unique digests, FK to stable account identity, timezone-aware issue/expiry and optional revocation time. Audit has stable actor/object references, timestamp, action and whitelisted non-secret change fields; no arbitrary request body. Index actor/time and object/time. One transaction commits the authorized change, session revocations and success audit or none of them. Failed authentication is not a successful business event. No functional audit edit/delete/query endpoints in F01. Do not invent task suspension.

**Bootstrap.** Local interactive command only; accept the credential via a non-echoing prompt, not an argument or committed fixture. Under the lifecycle lock create exactly one active Dirección, only when no account exists (inactive accounts also prevent bootstrap). Record the local provisioning action and new account distinctly; do not attribute the operation to a human who has not authenticated. No unauthenticated HTTP provisioner.

**HTTP contract (planned, not executed):**

| Endpoint | Input and permission | Success |
|---|---|---|
| POST `/api/auth/login` | Identifier, password; trusted mutation | 200 current account and session cookie |
| GET `/api/auth/me` | Valid current session | 200 identifier and server role |
| POST `/api/auth/logout` | Valid current session; trusted mutation | 204, revoke server session and clear cookie |
| GET `/api/accounts` | Current active Dirección | 200 list of operational accounts without credential or session fields |
| POST `/api/accounts` | Current active Dirección; identifier, valid role, initial password | 201 active account; atomic creation audit |
| POST `/api/accounts/{id}/deactivate` | Current active Dirección; target ID, trusted mutation | 200 inactive account; atomic revocation and audit |

Use 401 for absent/invalid authentication, 403 for forbidden operations or origin/header, 404 for an authorized lookup of an absent target, 409 for duplicate identifier or last Dirección, 422 for invalid input. Never take actor or acting role from request data.

**Proof required:** CP-01-01–03, CP-02-01–03, partial CP-02-04; verify denial with previous session, controlled clock, actual independent PostgreSQL transactions for simultaneous deactivations and forced rollback before audit commit. F04 must prove the task-dependent remainder of CP-02-04.

For two simultaneous self-deactivations by the only two active Dirección accounts, expect one success, one last-account conflict, one active Dirección and one success event. For cross-deactivation the losing actor is inactive and must be denied authentication, not treated as authorized. Coordinate login versus deactivation, logout versus a queued mutation, expiry during a lock wait, and competing bootstrap attempts using independent connections and barriers. Check rollback from a fresh connection. These are technical regressions, not new official CP/CT.

**Implementation amendment.** `0003_identity_bootstrap` allows an absent actor only for `account.bootstrap` with explicit local CLI provenance. It does not substitute the newly created account for the actor. Downgrading past that revision fails if a local bootstrap event exists. F02/F03 use the request dependency to obtain an authorization resolver rather than an account UUID. The application resolves it on the operation's connection before business work and again before commit, so expiry during a later object lock also rolls back the operation.

**F04 verification amendment.** The proof marked partial above was superseded by the integrated CP-02-04 flow. `test_task_required_even_for_direction_and_deactivation_denies_save` verifies suspension, session revocation, rejection of a later save and preservation of the earlier revision and author. See the [current matrix](../traceability/avance-02.md).
