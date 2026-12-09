# 003 — Migrate presentation, not authority

**Context:** the pre-SRS prototype contains valuable visual assets but browser-simulated identities, permissions and persistence.

**Decision:** retain reference history on `dev` and `feature/prototipoV2`. Carry forward only selected styles/assets into the React shell. Do not port `app.js` or expose two operational entrypoints.

**Alternative:** wrap the existing script in a React component. This would preserve divergent state and imply that unverified workflows function.

**Consequence:** screens return incrementally when backed by verified behavior. A minimal shell is intentionally less complete visually.
