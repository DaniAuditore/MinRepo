# Executable infrastructure BDD

`backend/tests/bdd/features/health.feature` uses `# language: es`; the steps in `backend/tests/bdd/steps/test_health_scenario.py` call the real FastAPI app via its test client. No database or authorization claim follows from liveness.

From `backend`: `uv run --locked pytest tests/bdd -q --junitxml=reports/bdd.xml` → exit **0**, **1 passed**. Starlette emitted one deprecation warning about the HTTPX test-client adapter.

Business CU implemented: **0/24**. Business CU with executable BDD: **0/24**. Automation and pass rates for official Annex C scenarios: **unknown**, not 100%; the original Annex C is unavailable. The sole infrastructure scenario passed (1/1), separate from those measures.
