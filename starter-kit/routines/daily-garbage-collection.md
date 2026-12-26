# Daily Garbage Collection & Doc-Gardening Agent Spec

Fights 6–12 month architectural entropy ("slop compounding": +81% code duplication, -70% refactoring moves) that human PR review and manual Friday cleanup days fail to stop.

---

## 1. Mission & Strict Scope Bounds
Run once daily (off-peak, e.g., `03:00 UTC`) as a **single-writer deterministic Blueprint** opening small, reviewable cleanup PRs:
- **Max PRs per day:** `3` (never flood human review queues).
- **Max diff per PR:** `<=200 LOC` and `<=5 files`.
- **Allowed zones:** **Green** and **Yellow** only. **Never touch Red-zone paths** (`auth/`, `billing/`, `payments/`, `migrations/`, `.github/workflows/**`, `CODEOWNERS`).
- **Behavior-preserving only:** Zero API, schema, or external behavior changes.

---

## 2. Deterministic Target Selection (No Free-Form "Find Stuff to Clean")
The agent MUST only act on concrete findings emitted by deterministic scanners:
1. **Duplication Scanner:** Exact/structural 5+ line duplicate blocks introduced in the last 14 days (extract to shared canonical helper only if >=3 call sites exist).
2. **Dead-Code & Unused Export Scanner:** Unused exports, unreachable private helpers, orphaned feature flags (cross-checked via `scripts/chesterton-fence-check.sh` before deleting anything!).
3. **Ratchet Shrinkage Pass:** Pick 1–2 low-risk offenders from `.ci/ratchet-baseline.json` (e.g., deprecated import or `@ts-ignore`), fix them, and **shrink the committed baseline in the same PR**.
4. **Doc-Gardening Pass:** Check `docs/codebase-map.md` and package `AGENTS.md` for broken file paths, renamed commands, or dead canonical anchors; open a Tier 0 docs PR fixing them.

---

## 3. Mandatory Verification Before Opening PR
Every GC PR must pass:
- Package lint + typecheck + selective tests,
- `scripts/ratchet-check.sh` (baseline unchanged or strictly lower),
- Diff-scoped mutation check (for code refactors) or broken-link check (for doc-gardening),
- Blind cross-model review confirming **zero behavioral change**.

If any check fails after **2 CI rounds**, close the draft PR automatically, log the failure to `logs/gc-failures.jsonl`, and do not retry the same file for 7 days.
