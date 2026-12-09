# PSMR contributor contract

Start with [current status](docs/planning/current-status.md), [scope](docs/planning/avance-02.md) and the [traceability matrix](docs/traceability/avance-02.md). Verify `git status --short --branch` and the current commit before working. Do not assume the latest conversation is the specification.

## Authority and boundaries

1. Delivered PSMR-SRS 1.2, 25 September 2026.
2. Official Avance 02 evaluation rubric.
3. Explicit, recorded implementation decisions.
4. Historical academic documents.
5. Legacy visual prototype.

If the first two sources are unavailable, mark the affected mappings unverified. Never infer an RF, CP, CT, permission, exception or page number from a similar July UC. Do not publish source PDFs without permission.

Phase 00 is infrastructure only. Avance 02 targets CU-01/02/04/05/06/07/08/18/19/23, with required CU-16 dependencies. Only a complete CU-16 counts. The denominator is always 24. Do not start a later phase implicitly.

## Implementation and evidence

- Implement new behavior test-first: link RF/CU/CP (or specify **infrastructure, not a CU**), run the smallest behavioral check, observe the intended failure, record command/result and commit RED. Implement, run, record and commit GREEN. Refactor only for a concrete improvement, recheck and commit separately. A broken environment is not RED.
- Use Spanish Gherkin (`# language: es`); preserve official `@CUxx`, `@CPxx_xx` and CT identifiers. Glue must exercise the application. Cover success, denials and alternate flows. No empty steps, mock business rules or fabricated history.
- Keep pure unit tests, infrastructure/integration tests and executable BDD separate. Run [verification commands](README.md) from the repository root or stated directory. Report unit line and branch coverage separately from combined execution. Record skipped checks and their reasons.
- Use one modular backend with synchronous persistence. Keep HTTP, application orchestration, domain rules and database access distinct. Create modules when they acquire a responsibility, not in anticipation of every CU. Never authorize operations in the UI.
- Use only synthetic data. No institutional systems, committed secrets, credential logging, cross-environment database reuse or broad CORS. Read [domain boundaries](docs/architecture/domain-invariants.md) before introducing any domain behavior.
- Keep local, reviewable Conventional Commits on the feature branch. Never automatically publish, merge to historical branches, rewrite history, stage unrelated files or discard local work.

## Definition of done and handoff

A CU is complete only after its RF and alternative flows, transverse rules, backend object permissions, persistence, required audit and UI are implemented; meaningful unit tests, genuine RED/GREEN, executable Gherkin/glue and traceable integration pass; quality checks and the matrix are updated. An infrastructure smoke test never completes a CU.

At each handoff update current status with the checked revision, commands, results, blockers, decisions, remaining scope and next phase. Explain superseded decisions in a new ADR or amendment; do not silently replace them. Keep raw reports out of Git unless small, sanitized and necessary.
