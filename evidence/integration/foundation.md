# Local integration evidence

| Operation | Observed result | Exit |
|---|---|---:|
| Anonymous Git HTTPS ref advertisement | `dev` matched `54d67ca`; no remote `feature/avance-02` at branch creation | 0 |
| Initial `docker version` | Client present; Linux engine named pipe missing | 1 |
| `docker desktop start --timeout 45` | Linux engine 29.2.1 subsequently responded | 0 |
| `docker compose --env-file .env.example --profile test --profile quality config -q` | All five services parsed; no secret values printed | 0 |
| `docker compose --profile test up -d --wait test-db` (isolated verification project) | PostgreSQL healthy at loopback port 55432 | 0 |
| `uv run --locked pytest tests/integration -q --junitxml=reports/integration.xml` | 2 passed, 0 skipped: HTTP and transactional migration in empty `psmr_test` | 0 |
| `uv run --locked alembic upgrade head --sql` | Generated PostgreSQL version table + version stamp only | 0 |
| `uv run --locked alembic upgrade head`; `uv run --locked alembic current` | Live isolated developer DB: `0001_baseline (head)`; separate SQL read returned `0001_baseline` | 0 |
| HTTP GET via actual Vite proxy on port 5173 | HTTP 200, `{"status":"ok"}` | 0 |
| Playwright accessibility snapshot, both servers running | Heading `Infraestructura de la fase 00`; status `API disponible` | Tool success |
| Stop only the verification API; reload browser | Visible `API no disponible`; no simulated fallback data | Tool success |

All DB URLs were injected into the process using disposable local credentials. The test confirms database/user identity and rolls back its transaction. No institutional data or services used. The initial browser load also identified a missing favicon; the shell now uses the existing decorative SVG.

Independent verification exercised GET, POST and an unknown path with deliberately invalid application DB configuration; liveness stayed operational without connecting. Its regression test was **added after GREEN**, not counted as a new TDD cycle. Final `uv run --locked pytest tests/integration -q --junitxml=reports/integration.xml`: **3 passed, 1 adapter warning**, exit 0, including the real DB migration. Final Ruff check and format check passed (15 files).
