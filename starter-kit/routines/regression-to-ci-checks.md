# Brownfield Routine: Regression History -> Structural CI Guardrails

Synthesizes `@bcherny`'s overnight historical-bug CI mining (30-40% past breakages prevented on Claude Code), `@marcos_placona`'s empirical TypeScript replication (catching 7/15 overfitted rules and locking in 14/41 = 34% structural checks), and `@CjrujoWesley`'s brownfield pre-edit principle ("install smoke detectors before letting an agent edit legacy code").

---

## When to Run
- **Before onboarding agents to a brownfield repo** (Phase 1 hardening, ahead of feature PRs).
- **Monthly / post-incident** on repositories merging 30+ PRs/week.

---

## Hard Anti-Overfitting Gate (Mandatory)
Without an explicit generalization constraint, agents memorize historical bugs by hardcoding repo-specific identifiers (~47% overfitted in `@marcos_placona`'s 59-commit TypeScript test).

Every generated check MUST pass this rule before commit:
> **"A check may not contain any table, column, folder, symbol, or script name that exists only in this repository. If the bug class cannot be expressed as a general structural type, lint, or AST rule, do not write the check."**

---

## 4-Step Execution Protocol
1. **Mine Real Bug Commits (Read-Only):**
   - Scan the last 50-100 `fix:` / revert / hotfix commits (`git log --grep='fix\|revert\|bug'`).
   - Filter out formatting tweaks, dependency bumps, and product-spec changes; keep only verified defects.
2. **Classify Static vs. Behavioral:**
   - **Static-checkable (target here):** Nullish/empty-string fallbacks (e.g., `sandboxKey ?? liveKey` keeping `""`), unsafe type casts, missing error-boundary wrappers, banned legacy APIs, unguarded migrations.
   - **Non-static (route to characterization/integration tests, NOT lint):** State machines, race/timing bugs, third-party API contract drift.
3. **Draft Structural Checks + Replay Verify:**
   - Prefer existing typecheck/linter/AST tools (`oxlint`, `ast-grep`, `ruff`, `mypy`, `tsc`) over custom scripts.
   - Replay each candidate rule against the **pre-fix commit** (must FAIL) and **post-fix commit** (must PASS).
   - Run the **Anti-Overfitting Audit**: reject any rule referencing repo-specific identifiers.
4. **Open Bounded Draft PR (Human Review Required):**
   - Add passing rules as a monotonic ratchet (`scripts/ratchet-check.sh`) if existing offenders exist, so legacy code doesn't block merges while new regressions fail immediately.
   - Report honest **in-sample catch rate** (e.g., `14/41 historical bugs`) and explicitly note that out-of-sample future prevention will be lower than the in-sample replay score.
