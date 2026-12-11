# 002 — Python API and typed independent browser client

**Context:** the final product needs typed public contracts, executable specifications and a buildable UI.

**Decision:** FastAPI/Pydantic and synchronous SQLAlchemy 2; React/strict TypeScript/Vite. Prefer standard HTTP and a small typed client today. Add libraries for forms, generated types or query caching only when a concrete use justifies them.

**Alternative:** extend the static prototype or add asynchronous database access immediately. Neither solves a measured need; browser-only checks cannot protect server data.

**Consequence:** two lockfiles and two test runners need independent verification. Synchronous request handlers keep database operations and transaction lifetime straightforward.
