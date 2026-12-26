# AGENTS.md — Repository Contract
<!-- Keep this file under 120 lines. Move deterministic rules to linters/CI, not prose. -->
<!-- Subdirectory-scoped AGENTS.md files override package commands and local zone rules. -->

## 1. Source of Truth & Tie-Breaker
- **Code over docs:** If any document, comment, or memory entry contradicts the live codebase or passing tests, **trust the code** and flag the stale doc in your PR description.
- **Map before grep:** Read `docs/codebase-map.md` before searching the repository. Never imitate files listed in its **Deprecated / Graveyard** section.
- **Canonical anchors:** Match the exact patterns of these blessed reference files:
  - Backend service / endpoint: `<path/to/canonical-service.ts>`
  - Repository / DB access: `<path/to/canonical-repo.ts>`
  - Unit / integration test: `<path/to/canonical.test.ts>`

## 2. Blast-Radius Zones (See `.ci/risk-tiers.yaml`)
- **Green Zone** (`docs/**`, `packages/isolated/**`): Autonomous edits allowed; keep PRs `<=300 LOC`.
- **Yellow Zone** (`src/domain/**`, `packages/shared/**`): Use Two-Lane flow (read-only archaeology memo → fresh editing session). Pin legacy behavior with characterization tests before editing untested paths.
- **Red Zone** (`src/auth/**`, `src/billing/**`, `migrations/**`, `.github/workflows/**`, `.ci/**`, `CODEOWNERS`): **STOP before writing code.** Produce a 30-line Program Design (call-stack diff, file-tree diff, type signatures) and wait for human approval. Open Draft PRs only.

## 3. Fast Verification Commands (Package-Scoped)
<!-- Always run targeted checks first; never run full monorepo suites inside inner edit loops. -->
- Lint (changed files): `<e.g., pnpm eslint --max-warnings=0 <files>>`
- Typecheck (package): `<e.g., pnpm --filter <pkg> typecheck>`
- Selective tests: `<e.g., pnpm vitest run <test-file>>`
- Ratchet check: `./scripts/ratchet-check.sh --baseline .ci/ratchet-baseline.json`

## 4. Hard Boundaries (CI-Enforced)
1. **No guardrail tampering:** Never modify linter configs, `tsconfig*`, `pyproject.toml`, `.github/workflows/**`, `CODEOWNERS`, or `.ci/ratchet-baseline.json` (except *shrinking* a baseline when you fix legacy debt).
2. **Read-only existing tests:** Never delete, skip (`.skip`, `@pytest.mark.skip`), or weaken existing test assertions unless the ticket explicitly specifies a contract change.
3. **Zero unsolicited refactors:** Edit only the functions required for the ticket. Log adjacent tech debt under *"Out-of-Scope Findings"* in the PR body.
4. **No secret or prod access:** Never read production credentials or add `.mcp.json` files inside skills/plugins.
5. **Hard CI cap:** Stop after **2 failed CI fix rounds** and escalate with a validated Handoff Map (`.ci/handoff-map.schema.json`).

## 5. Mandatory Escape Hatch (Abort & Escalate)
If requirements are contradictory, a Red-zone boundary is crossed, an existing test appears to assert an obsolete contract, or git archaeology (`scripts/chesterton-fence-check.sh`) shows an incident workaround you cannot prove is obsolete:
- **DO NOT guess, monkey-patch, or silence the check.**
- Leave the ambiguous site untouched, add a `// ESCALATE(<ticket-id>): <reason>` note if needed, write your current state to `handoffs/<ticket-id>.json`, and return control to a human with the exact file:line and options.

## 6. Off-Hot-Path Friction Logging
After finishing a task, log at most **2 friction points** (flaky tests, missing scripts, stale docs) with repro command and estimated wasted time via the `log-papercut` workflow. **Never fix unrelated harness friction mid-task.**
