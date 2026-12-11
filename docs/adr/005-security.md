# 005 — Revocable server sessions and object authorization (future)

**Context:** role alone is insufficient; deactivation must revoke access while preserving history.

**Decision:** for F01, design revocable, high-entropy server sessions with HttpOnly cookies, Secure over HTTPS, suitable SameSite and CSRF checks for mutations. Prefer Argon2id. Authorize every operation and object on the backend using current account, role, sensitivity and assignment. Keep origins restrictive and avoid sensitive logs.

**Alternative:** browser role selectors, localStorage bearer secrets or unrevocable claims cannot enforce immediate revocation and object permissions.

**Consequence:** F01 needs a transaction model, expiry/revocation tests, safe error mapping and server-side policy. This decision does not implement authentication or define missing SRS predicates.
