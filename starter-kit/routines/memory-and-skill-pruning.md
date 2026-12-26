# Memory, Skill & Self-Improvement Maintenance Routine

Prevents memory bloat, stale-doc poisoning (~90% agent failure rate on stale docs), 75–88% routine re-read token leaks, and reward hacking.

---

## 1. Cadence & Minimum Intervals
> **Hard Rule:** Never schedule polling or maintenance routines more frequently than **1 hour** (frequent empty wakes leak 75%–88% of tokens to re-reading chat history).

| Cadence | Owner / Job | Scope |
| --- | --- | --- |
| **Every 4 Hours** | `janitor-rsi` Bot | Deduplicate memory vs. `SKILL.md`, flag contradictions, archive stale entries (never truncate mid-sentence) |
| **Nightly** | Complaint Clustering Job | Cluster off-hot-path `log-papercut` friction issues into bounded fix PRs (risky changes wait for human review) |
| **Weekly** | Fawkes Regression Loop + Doc Gardening | Convert rejected/reverted bot PRs into regression evals; prune stale `docs/` entries |
| **Quarterly + Every Model Upgrade** | Blinded Ablation Audit | Run 3-replicate blinded A/B + word-deletion evals on `AGENTS.md` and skills; auto-delete anything that fails threshold |

---

## 2. 4-Hour Memory Janitor Protocol
1. **General-Rule Test:** Every durable memory entry must pass: *"Would this make sense to an engineer who was not in that session?"* Delete session anecdotes; keep only general rules.
2. **Zero Overlap With `SKILL.md`:** Delete any memory entry already codified in a skill, linter, or `AGENTS.md`.
3. **Append-Only Archival (Never Truncate):** Never auto-summarize or truncate memory indices in place (compaction truncates rules mid-sentence). Move retired entries to `memory/archive/YYYY-MM.md` with an explicit diff.
4. **Conflict Detection:** When two rules contradict each other or live code, flag both for human resolution—do not silently pick one.

---

## 3. 3-Tier Skill Registry & Promotion Rules
Store all skills in one versioned Git repository with 3-stage lazy loading (~100-token metadata always loaded; `SKILL.md` strictly **<500 lines** loaded on invocation; scripts loaded on demand; **zero `.mcp.json` files**):
- **Tier 1 — `Domain`:** Requires `spec.md` + 3–5 real test prompts + automated security scan + 1 peer approval.
- **Tier 2 — `Core`:** Must beat raw frontier model beyond noise band on blinded A/B ablation + pass trajectory evals + platform team review.
- **Tier 3 — `Always-On`:** Hard cap at **<=100 skills** (~10k tokens total metadata budget). Any skill with **<5 invocations/quarter** is auto-demoted or archived.

---

## 4. Non-Gameable Self-Improvement Defenses
1. **Hidden Grader:** Holdout eval prompts and scoring rubrics live *outside* every worker bot's workspace and context.
2. **Transcript-Blind Independent Review:** The harness assigns a different model family to grade proposals using only `(spec, diff, CI/runtime signals)`.
3. **Blinded Ablation + Pre-Registered Prune Rule:** Run 3 isolated replicates on clean commits (A: new rules, B: domain-only, C: minimal), strip branch names/SHAs, and **auto-delete** any rule/skill that fails a pre-registered threshold (e.g., median must beat baseline by `>=2` points).
4. **Immutable Guard Paths + Negative Proofs:** Every new check/spec requires a broken fixture that **must fail** so no check can pass vacuously.

---

## 5. Off-Hot-Path Friction Capture (`log-papercut`)
At the end of a task, each agent may file **at most 2 complaints** about tooling/doc friction (flaky test, missing script, misleading map) containing:
- Exact repro command,
- Estimated turns/minutes wasted,
- Suggested deterministic fix.

**Agents never fix unrelated friction mid-task.** The nightly job deduplicates complaints by root cause and opens small PRs (Tier 0–1 auto-queued; Tier 2–3 held for human approval).
