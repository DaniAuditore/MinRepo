# Skill Registry

**Delegator use only.** Any agent that launches sub-agents reads this registry to resolve compact rules, then injects them directly into sub-agent prompts. Sub-agents do NOT read this registry or individual SKILL.md files.

See `_shared/skill-resolver.md` for the full resolution protocol.

## User Skills

| Trigger | Skill | Path |
|---------|-------|------|
| When user says "judgment day", "judgment-day", "review adversarial", "dual review", "doble review", "juzgar", "que lo juzguen". | judgment-day | `C:\Users\ender\.config\opencode\skills\judgment-day\SKILL.md` |
| When creating a pull request, opening a PR, or preparing changes for review. | branch-pr | `C:\Users\ender\.config\opencode\skills\branch-pr\SKILL.md` |
| When writing Go tests, using teatest, or adding test coverage. | go-testing | `C:\Users\ender\.config\opencode\skills\go-testing\SKILL.md` |
| When creating a GitHub issue, reporting a bug, or requesting a feature. | issue-creation | `C:\Users\ender\.config\opencode\skills\issue-creation\SKILL.md` |
| When user asks to create a new skill, add agent instructions, or document patterns for AI. | skill-creator | `C:\Users\ender\.config\opencode\skills\skill-creator\SKILL.md` |

## Compact Rules

Pre-digested rules per skill. Delegators copy matching blocks into sub-agent prompts as `## Project Standards (auto-resolved)`.

### judgment-day
- Resolve skills before launching judges: search Engram for `skill-registry`, fallback to `.atl/skill-registry.md`, then inject matching compact rules into all judge/fix prompts.
- Launch exactly two independent blind judge sub-agents in parallel with identical target and criteria; do not let judges know about each other.
- Judges classify findings as CRITICAL, WARNING (real), WARNING (theoretical), or SUGGESTION; theoretical warnings are informational and non-blocking.
- Synthesize results as Confirmed, Suspect A, Suspect B, or Contradiction before deciding fixes.
- Round 1 requires user confirmation before fixing confirmed issues; later rounds re-judge only confirmed CRITICALs.
- After two fix iterations with remaining issues, ask the user whether to continue or escalate.

### branch-pr
- Every PR MUST link an approved issue with `status:approved`; blank or unlinked PRs are blocked.
- Branch names MUST match `^(feat|fix|chore|docs|style|refactor|perf|test|build|ci|revert)/[a-z0-9._-]+$`.
- PRs MUST have exactly one `type:*` label matching the PR template selection.
- PR body MUST include linked issue, PR type, summary, changes table, test plan, and checklist.
- Use conventional commits matching `type(scope): description`; never add `Co-Authored-By` trailers.
- Run relevant checks before opening or merging PRs.

### go-testing
- Prefer table-driven tests for multiple cases; include success, failure, and edge cases explicitly.
- Test Bubbletea model state transitions by calling `Model.Update()` directly with `tea.Msg` values.
- Use `teatest.NewTestModel` for interactive TUI flows and wait for completion before asserting final state.
- Use golden files for stable visual/text output comparisons; keep update behavior explicit.
- Use `t.TempDir()` for filesystem tests and interfaces/mocks for side-effect-heavy code.
- Skip real command integration tests under `testing.Short()` when appropriate.

### issue-creation
- Issues MUST use a bug report or feature request template; blank issues are disabled.
- Search existing issues before creating a new one to avoid duplicates.
- New issues automatically receive `status:needs-review`; a maintainer MUST add `status:approved` before PR work.
- Bug reports require reproducible steps, expected behavior, actual behavior, OS, agent/client, and shell.
- Feature requests require problem description, proposed solution, and affected area.
- Questions belong in Discussions, not issues.

### skill-creator
- Create a skill only for reusable AI guidance, non-trivial conventions, or complex repeatable workflows.
- Do not create a skill for one-off tasks, trivial patterns, or duplicated existing documentation.
- Skill folders use `skills/{skill-name}/SKILL.md` with optional `assets/` and `references/`.
- SKILL.md frontmatter MUST include `name`, `description` with Trigger text, `license`, `metadata.author`, and `metadata.version`.
- Keep critical patterns actionable and examples minimal; do not add keyword sections or long troubleshooting blocks.
- References should point to local files, not web URLs.

## Project Conventions

| File | Path | Notes |
|------|------|-------|

No project-level convention files were found in the project root.

Read the convention files listed above for project-specific patterns and rules. All referenced paths have been extracted — no need to read index files to discover more.
