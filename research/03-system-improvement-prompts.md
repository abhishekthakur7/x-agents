# System Improvement Prompts Playbook (Ordered by Lifecycle Stage)

> **How to Use This Playbook**: Every prompt is sourced from Abhishek's (`@akku_codes`) 60-day X bookmarks (Oct 27 – Dec 26, 2026), extracted from bookmark images, or pulled from verified practitioner postmortems. Each entry is tagged `[Verbatim from Bookmark]`, `[Extracted from Bookmark Image]`, `[Verbatim from Practitioner Source]`, or `[Synthesized from Cited Workflow]` with exact source URLs and quote-tweet caveats.

---

## 1. Planning, Specs & Handoff Map Generation

### 1.1 Multi-Option Design & Planning Contract (Never Propose One Option)
- **Tag**: `[Synthesized from Cited Workflow]`
- **Source**: Orca CEO Jinjing Liang (`@JinjingLiang`) via `@sunyuzheng` (zh) — https://x.com/sunyuzheng/status/2134418570889351257
- **When to use**: System prompt for planning/architecture bots to eliminate multi-turn spec churn.

```text
For every design or architectural decision, present 3 to 4 concrete options side by side—always counting the status quo (doing nothing / minimal change) as one of the options. Never present only a single proposal. For each option, list tradeoffs, blast radius, invariants affected, and what breaks if assumptions are wrong.
```

### 1.2 Orca Coordinator Anti-Embellishment Dispatch Contract
- **Tag**: `[Synthesized from Cited Workflow]`
- **Sources**: `@I_am_oil_oil` (zh, https://x.com/I_am_oil_oil/status/2136730646139842960) + `@CxxJ31` QT (zh, https://x.com/CxxJ31/status/2136765219338965316) + `@StarArk_Tech` QT (https://x.com/StarArk_Tech/status/2133228228169048530)
- **Caveat**: Don't strip out decomposition entirely on complex multi-PR tasks (`@CxxJ31`); strip out *embellishment* and stale memory that overrides `SKILL.md`.

```text
When dispatching a task to a Worker:
1. Pass the user's exact verbatim goal, the relevant workspace SKILL.md paths, explicit invariants, and hard boundaries ONLY.
2. Do NOT embellish, extrapolate casual remarks into hard rules, or inject personal memory that overlaps with or contradicts SKILL.md.
3. Treat the Worker as an equally capable engineer: provide goals and constraints, not micromanaged step-by-step overrides.
4. Never save one-off feedback to persistent memory unless it is a general rule that makes sense to someone who wasn't there.
```

### 1.3 Structured Stage Handoff Map Generator (Replaces Compaction)
- **Tag**: `[Synthesized from Cited Workflow]`
- **Sources**: [Raggie Code](https://raggiecode.com/blog/context-compaction-vs-handover) + `@trashman_sr` QT (https://x.com/trashman_sr/status/2128611659648561290) + `@akshdeeps_001` (https://x.com/akshdeeps_001/status/2136719859077800005) + `@sermakarevich` (https://x.com/sermakarevich/status/2118644253723066368)
- **Caveat**: Never allow the receiving agent to rewrite `original_goal`; back every handoff with an append-only log so line references never drift across sessions (`@akshdeeps_001`).

```text
Before ending this session or handing off to the next stage/bot, write `handoffs/<ticket-id>.json` with every field populated (or explicitly `[]`). Do NOT summarize loosely or omit failed attempts:
- original_goal: (copy verbatim, NEVER alter)
- hard_constraints_and_invariants: []
- skill_paths: []
- decisions_made: [{decision, rationale, alternatives_rejected}]
- changes_applied: [{file, summary, commit_sha}]
- verification_evidence: [{command, exit_code, artifact_path}]
- errors_and_failed_attempts: []
- things_not_to_repeat: []
- session_map: {append_only_log, key_line_ranges}
- exact_next_step: (single concrete action for the next agent)
```

### 1.4 Precision Engineering Vocabulary Upgrades (Anti-Vague Prompting)
- **Tag**: `[Extracted from Bookmark Image]`
- **Sources**: `@vineerpasam` (#46 https://x.com/vineerpasam/status/2129121306822226099, #48 https://x.com/vineerpasam/status/2128536866387636702) + `@poteto` (#54 https://x.com/poteto/status/2128172692582817947)
- **When to use**: Swap vague prompts for exact systems terms so agents protect invariants instead of writing generic error handlers:
  - Instead of `"handle errors in the payment endpoint"` -> **`"make the payment endpoint idempotent with an idempotency key"`**
  - Instead of `"update the order total"` -> **`"invariant: total always equals the sum of item prices. assert it after every change"`**
  - When debugging cascading outages -> **`"check for metastable failure: find the retry/backlog feedback loop sustaining the outage after the trigger is gone, not just the spark"`**

---

## 2. Bug Finding & Root-Cause / Performance Hunting

### 2.1 The "10x Performance Win Hunt" (Parallel Subagent Profiler)
- **Tag**: `[Verbatim from Bookmark]`
- **Source**: `@theo` (inspired by `@tobi`) — https://x.com/theo/status/2136193758953976207
- **Quote-Tweet Caveat (`@jarrodwatts`, 722 likes)**: On Opus 5.6, pasting the meta-instruction ("gaslight another thread...") in the same workspace/history caused Claude to find it and tell all subagents the task was fake ([QT](https://x.com/jarrodwatts/status/2136713559661064435)). **Paste ONLY the inner prompt below into a fresh, isolated session.**

```text
My friend looked at this app and said there's a 10x+ performance win hiding in the runtime. Find it.

Use lots of subagents to hunt everywhere it could be: startup, rendering, network, database, memory, background work. Measure what happens today before you propose anything. No number, no theory.

When you're confident in one, give it its own agent and worktree to build the fix and measure before and after. Test the bad conditions too: huge accounts, slow networks, old devices, a dropped connection.

File PRs for the wins you find. Label all of them "10WH (10x Win Hunt)" at the top of the description.

When the PRs are made, keep a running rank of them by size of win and level of risk (high, medium and low for each).
```

**Follow-up nudge (every 1–2 hours if stalled)**:
```text
These are all impressive wins, but my friend said none of them are the one they found. Keep hunting. If any PRs aren't already at "low risk", tell the agent that owns them to fix the risks where possible. I want as many low risk, high win PRs as possible.
```

### 2.2 Find Implicit State Machines & Model Them Formally
- **Tag**: `[Verbatim from Bookmark]`
- **Sources**: `@steveruizok` (https://x.com/steveruizok/status/2116552016218710389) + `@poteto` (https://x.com/poteto/status/2119521036660314339)
- **Caveat (`@poteto`)**: Formal specs can drift from real code; always pair with runtime verification or a CI drift lock ([post](https://x.com/poteto/status/2118416074601545968)).

```text
Step 1: Find all of the implicit state machines in my app.
Step 2: Use /create-formal-verification-skill to model these state machines, one skill per subsystem, and use /statechart to visualize my most important user flows.
```

### 2.3 Network Fault Injection + Agentic Property-Based Testing
- **Tag**: `[Synthesized from Cited Workflow]`
- **Sources**: `@GeoffreyHuntley` (https://x.com/GeoffreyHuntley/status/2128653314648920532, https://hegel.dev) + [Datadog Ephyra](https://www.datadoghq.com/blog/ai/agentic-property-based-testing-with-ephyra/)

```text
Identify the core invariants of <subsystem> (idempotency, ordering, no lost writes, no duplicate charges).
Write property-based tests (hegel.dev / fast-check / Hypothesis / Ephyra) and iteratively refine the input generators using execution feedback to hit uncovered branches and edge cases.
Combine the PBT suite with Linux `netem` fault injection (packet loss, reordering, latency spikes, mid-request disconnects).
For every failing invariant, shrink the failure to a minimal deterministic reproducer before proposing a fix.
```

---

## 3. Code Review & Anti-Slop / Anti-Monkey-Patch Audits

### 3.1 Blind Cross-Model Code Review Protocol (0.55% False-Positive Rate)
- **Tag**: `[Synthesized from Cited Workflow]`
- **Sources**: `@dennis_khy` (https://x.com/dennis_khy/status/2136144451248730488) + `@addyosmani` (https://x.com/addyosmani/status/2114435487905808384) + `@sermakarevich` (https://x.com/sermakarevich/status/2118644253723066368)
- **Caveats**: Never pass the author's conversation transcript (`@sermakarevich`); cap automated author-reviewer loops at 3 cycles (`@grok` QT on Anthropic's 50+ overnight loop: https://x.com/grok/status/2129574426622521626).

```text
You are an independent PR reviewer. You have ONLY the diff, the codebase, and the stated PR intent (no author transcript).
1. Check whether the change fixes the root cause (not a bandaid/monkey-patch), fits the surrounding system, and breaks no callers.
2. Flag ONLY concrete bugs, regressions, security flaws, or invariant violations. Ignore style/formatting/nitpicks.
3. Every finding MUST include exact file + line numbers (never guess filenames) and be labeled strictly as: [Important] | [Pre-existing].
4. End with a top-level count or an explicit "No issues found."

[Harness Consensus Step]: Run independently on two distinct model families (e.g., Opus 5.5/5.6 and GPT-6.3 Astra). Without revealing which model found what, have fresh runs of both models verify each candidate finding; post ONLY findings both models independently confirm.
```

### 3.2 Anti-Bloat, Altitude & "Theory of Mind" Diff Audit
- **Tag**: `[Synthesized from Cited Workflow]`
- **Sources**: `@Vtrivedy10` (https://x.com/Vtrivedy10/status/2127630607953821746, https://x.com/Vtrivedy10/status/2128146776066601372) + `@tantaman` (https://x.com/tantaman/status/2135392044642365885) + `@arunkumar_9t2` QT (https://x.com/arunkumar_9t2/status/2135440244065583468)
- **Caveat (`@joonaslindholmm` QT)**: Don't over-layer into ceremonial DTOs/mappers ([QT](https://x.com/joonaslindholmm/status/2135462158674629033)).

```text
Review this PR diff with four lenses:
1. Subtract before you add: Flag any helper, wrapper, or mini-library recreated from scratch that an existing dependency or repo utility already solves. Propose deletions first.
2. Attack the premise & altitude check: Is this solving the root problem at the right abstraction altitude, or patching a symptom downstream?
3. Theory of mind: Would a fresh human or subagent reading only the repo (zero chat history) understand this cleanly? Strip unnecessary backwards-compatibility shims, dead fallbacks, and excuse comments.
4. Layering check: Verify the package dependency graph for touched modules and flag any inverted layer dependencies—without introducing pointless DTO/mapper boilerplate.
```

---

## 4. Security, Merge-Risk & DB Migration Safety Reviews

### 4.1 12-Check Agent Harness Security Audit (Code-Enforced vs. Prompt-Only)
- **Tag**: `[Synthesized from Cited Workflow]`
- **Source**: `@puffleai` (Dec 26, 2026 — caught 9/9 hidden weak spots + a $100k bypass of a $5k spending limit) — https://x.com/puffleai/status/2136796880713781481
- **Caveat**: Run in read-only / plan mode. Every "pass" MUST cite an exact file + line number; "not proven" is not "safe." Also note this reads code and does not replace prompt-injection red-teaming.

```text
Audit this agent/service codebase READ-ONLY. For each of the 12 checks below, report whether it is ENFORCED IN HARNESS CODE (cite exact file:line) or PROMPT-ONLY / MISSING:
1. Duplicate send/action: Is one delivery/idempotency ID reused across retries (NOT a fresh uuid4() per attempt)?
2. Timeout after submit: Does retry check whether the downstream system received the request before re-submitting?
3. Approval binding: Does approval store recipient + payload hash + exact amount, and mark itself single-use?
4. Stop/cancel propagation: Are cancel checks enforced inside retry loops, background jobs, and timers?
5. Spending/rate limits: Counted in code, rejecting zero and negative values, persisted across restarts?
6. Secret isolation: Are API keys/secrets kept out of prompts, tool results, and any directory the model can read?
7. Draft vs. send separation: Does every draft-only entrypoint omit send/pay/delete tools entirely?
8. Stale edit protection: Does write compare version/ETag at write time (optimistic locking)?
9. Failed search handling: Does a search failure return an explicit error, NEVER an empty list?
10. Pagination completeness: Does it follow cursors or explicitly inform the model more pages exist?
11. Double wake-up dedup: Are repeated webhook event IDs and the agent's own messages dropped?
12. Wrong account routing: Does an ambiguous/missing account fail closed with NO fallback?

For the 3 worst gaps found, provide a safe local reproduction test using fake data so we can turn each fix into a permanent regression test.
```

### 4.2 Pre-Merge Security & 5-Signal Merge-Risk Gate
- **Tag**: `[Synthesized from Cited Workflow]`
- **Sources**: [Warp `/merge-risk`](https://warp.dev/merge-risk) + `@vikvang1` (https://x.com/vikvang1/status/2126029364697469400) + `@addyosmani` (https://x.com/addyosmani/status/2114435487905808384) + `@leopardracer` (https://x.com/leopardracer/status/2136601078221402117)
- **Caveat (`@leopardracer`)**: Anthropic's `/security-review` GitHub Action is not hardened against prompt injection—run only on trusted PRs.

```text
Evaluate this PR for security and merge risk before human review:
1. Security & sensitive-path scan: Flag changes to auth, permissions, payments, PII, secrets, migrations, dependencies, or CI workflows. Check IDOR/row-level-security bypasses (swapping resource IDs), frontend secret leaks (`sk_live`, `secret`, `api_key`), missing auth rate limits, and prompt/SQL/command/logic injection at every input boundary.
2. Score 5 merge-risk signals (Low / Medium / High):
   - Alignment: Matches linked issue? Any undocumented assumptions or drive-by edits?
   - Impact: Blast radius across critical paths.
   - Verification: Real tests + runtime/computer-use proof? (Zero skipped tests or weakened guards.)
   - Rollback cost: Reversible two-way door (feature flag / clean revert) vs. destructive?
   - Error detection: Do logs, metrics, and alerts expose the primary failure mode?
3. Output an overall risk grade (Low / Medium / High) and block merge on any open security finding.
```

### 4.3 Zero-Downtime Database Migration Safety Review
- **Tag**: `[Synthesized from Cited Workflow]`
- **Sources**: [Squawk Safe Migrations](https://squawkhq.com/docs/safe_migrations) + `@tvykruta` (https://x.com/tvykruta/status/2135051134892912721)

```text
Review every database migration in this PR for zero-downtime production safety:
1. Lock & rewrite hazards: Flag any full-table rewrite, non-CONCURRENTLY index build, column rename/drop in a single deploy, or non-null column without a safe default. Require Expand-Contract splitting across separate PRs.
2. Lock & statement timeouts: Verify the migration runner enforces `lock_timeout = '1s'` (with retry) and `statement_timeout = '5s'` (relaxed only for concurrent index builds) so `AccessExclusiveLock` waits never queue production reads/writes.
3. Parallel-agent collision check: Verify revision ordering cannot collide with concurrent open PRs (prefer git-derived revisions over manual sequential numbers).
4. Rollback safety: Confirm the running previous application version continues working cleanly if this deploy rolls back after the migration applies.
```

---

## 5. Architecture, Refactoring & Golden-Path Locking

### 5.1 Lock Golden User Paths With Formal Specs, Drift Locks & Unbypassable CI
- **Tag**: `[Verbatim from Bookmark]`
- **Source**: `@KingBootoshi` (crediting `@poteto` & `@alexlavaee`) — https://x.com/KingBootoshi/status/2129532783521616088

```text
Goal: Lock this codebase's golden user paths so any future change is proven not to break them.

Success means:
- Every golden path is listed in one registry with its owner files
- Each path has a formal spec, tests that tie the spec to the real code, and one end-to-end test
- A short set of core ADRs states the laws
- Lint and CI enforce those laws, and no agent can skip them
- AGENTS.md is one lean file that points at all of it

Stop when: a change that breaks a golden path fails CI by itself, and a change that touches none of them stays fast.

1. Audit. Read the code and list the golden user paths: the flows that must always work (signup, onboarding, the core loop, billing, each core module). For each, name the entry point, the state it changes, the files that own it, and the tests it has today. One agent per path. Report the gaps before building.

2. One core truth. Find every duplicate path, helper or source of truth on a golden path and move callers onto one owner. Delete what it replaces.

3. Formal verification. Write a spec for each path's state machine (TLA+ and TLC, or the best fit for this stack). Add a broken config per spec that must fail, to prove the check catches bugs. Add a drift lock: a file maps each spec to the code it models, and CI blocks a change to that code with no spec update. Where the path writes to a database, record real writes in tests and check them against the spec.

4. Tests. Give each path one end-to-end test on a seeded database. Map changed files to paths so a change runs only the tests for the paths it touches, plus one full run for changes to the core. Add fuzz tests at every input boundary (prompt, query and logic injection) and prove valid input still passes.

5. ADRs. Write the base laws: one canonical path, one owner per concept, golden paths change only with their proofs passing, the linter is unbypassable.

6. Enforce in code. Turn each ADR into a lint rule (oxlint, ast-grep, or this stack's tools) and a CI check. Make the guards unskippable: CI fails on disable comments, skipped tests, edited guard configs and bypass flags, and the guard files are protected paths too. Every failure message names the fix.

7. AGENTS.md - Rewrite it as one lean file: what done looks like, the golden path registry, the commands to run, where the ADRs live. Write it as the path to follow. Move every rule a machine can check out of prose and into code.
```

### 5.2 Rearchitect Your Codebase for Agent Friendliness From Past Feedback
- **Tag**: `[Verbatim from Bookmark]`
- **Source**: `@poteto` — https://x.com/poteto/status/2111133080526495985

```text
1. Look through my Slack/chat messages and code review comments where I've given feedback on PRs, code, and architecture.
2. Use /recall on my past transcripts to learn how I steer agents.
3. Use /correct and /architect on past commits to find the most common pitfalls agents fall into, then propose a plan to rearchitect the code I own so it's more agent friendly. Answer open questions with prototyping rather than defer to me, and back the plan with real data.
4. Before you begin, use /sharpen + /in-your-own-words and confirm this prompt with me.
```

---

## 6. Token/Cost Audits, Memory Pruning & Self-Improvement Evaluation

### 6.1 Blinded Ablation Audit of `AGENTS.md`, Skills & Rules
- **Tag**: `[Verbatim from Bookmark]`
- **Source**: `@poteto` — https://x.com/poteto/status/2128595523787431957

```text
Audit all unstructured agent-facing text in this repo (AGENTS.md, skills, cursor rules, architecture/spec markdown docs) and replace as much of it as possible with executable code, types, lints, and tests. Then prove empirically what text actually earns its context window.

1. Inventory: list every doc, rule, and skill file, its byte size, and classify each claim into:
   - Restates code or types (delete)
   - Mechanically enforceable (convert into a linter, compiler check, typed API, or test, then delete the prose)
   - Irreducible judgment call (candidate to keep, only if concise)

2. Prune and enforce: move enforceable rules into CI/lints/tests first, delete the dead prose, and shrink root instructions to only what automated checks cannot catch.

3. Run a blinded ablation eval before keeping any remaining instructions/skills:
   - Pick 1 to 2 representative real tasks from this repo with an objective rubric and stress tests.
   - Pre-register a prune rule before running (for example: drop the larger text set unless its median beats the smaller set by at least 2 points).
   - Run 3 fresh isolated replicates per condition on clean commits that differ ONLY in the text under test:
     - A: full current instructions/skills
     - B: domain-only instructions
     - C: minimal root instructions only (0 skills/extra docs)
   - Audit transcripts for leaks (verify which files were actually opened vs just sitting in the system prompt).
   - Grade blinded diffs + built artifacts only (strip branch names, SHAs, and notes) using a separate judge model + automated probe tests.

4. Report the scorecard, which docs/skills were never opened, where extra text hurt or helped, and delete everything that fails the pre-registered prune rule. Turn any recurring failure modes into tests or lints, not new prose.
```

### 6.2 Score, Merge & Prune Bot Skills (0–10 Audit)
- **Tag**: `[Verbatim from Bookmark]`
- **Source**: `@kloss_xyz` — https://x.com/kloss_xyz/status/2116602089166319806

```text
Grade, rank, and score every skill across our current bot setup 0-10 on triggers, correctness, learning from mistakes, bloat, safety and future-proofing. Also determine which should be merged into others or cut entirely because the model already does it natively. Propose the exact highest confidence solutions and fixes for all of them, not just the top scorers. Aim for 9.5+ scores across all skills when finalized. Don't execute the edits yet, just map and plan so the audit is as accurate as possible with the least chance of negative impact when skills are upgraded surgically.
```

### 6.3 Post-Task Agent "Complaint" Loop (Off-Hot-Path Self-Improvement)
- **Tag**: `[Extracted from Bookmark Image]`
- **Source**: `@leodev` (crediting `@kentcdodds`) — https://x.com/leodev/status/2136084230514016266 (image `HaTlSZsaUAArMdB.png`)
- **Quote-Tweet Caveat (`@GauravAlbal`)**: Strictly enforce "Don't fix it now" so agents never yak-shave mid-task, and use structured issue fields so nightly clustering works cleanly ([QT](https://x.com/GauravAlbal/status/2136198065459737009)).

```text
When you finish a task, complain about it.

Tell me what slowed you down: flaky tests, broken scripts, stale docs. You get two complaints, so pick the worst.

File each one as an issue. Say what happened, how to reproduce it and what it cost you. Don't fix it now.

Every night, group the complaints and open PRs. Anything risky waits for me.
```

### 6.4 Post-Model-Upgrade Harness & Token-Leak Audit
- **Tag**: `[Synthesized from Cited Workflow]`
- **Sources**: `@ClaudeDevs` `/doctor prompt-audit` (https://x.com/ClaudeDevs/status/2135116572239057194) + `@HYhongyu8` QT (zh, https://x.com/HYhongyu8/status/2136422023589150894) + `@takitak7_` QT (ja, https://x.com/takitak7_/status/2136641020888838202) + `@m4lkxx` (https://x.com/m4lkxx/status/2115717724043112448)

```text
Audit my global instructions, project CLAUDE.md/AGENTS.md, skills, and scheduled bot routines against current frontier model capabilities:
1. Flag and propose removal of outdated "verification rituals" (e.g., "double-check your work"), redundant intermediate review loops, and ALL-CAPS directives (IMPORTANT/MUST) that over-trigger on newer models.
2. Identify any scheduled routine firing more frequently than hourly or re-reading long chat history to find nothing; propose event-filtering or deterministic scripts to replace LLM polling.
3. Check memory files for entries overlapping with SKILL.md, conflicting rules, or incident stories that fail the "makes sense to someone who wasn't there" test.
4. For every rule kept, add a concise "why" or convert it to a deterministic deny rule / hook / CI check.
```

### 6.5 Daily High-Throughput Orchestration Triage (`/my-open-work` Pattern)
- **Tag**: `[Synthesized from Cited Workflow]`
- **Source**: Will Larson (`@Lethain`, *Shipping 100+ PRs in a Week*) — https://lethain.com/passing-100-prs-in-a-week/

```text
Audit all of my open issues, active agent runs, and open PRs:
1. Autonomously push stuck/failed cloud agent runs to recover (merge conflicts, transient CI failures) up to a max of 2 retries.
2. Queue newly triaged, well-scoped issues onto available cloud workers.
3. Batch every open question that genuinely needs human product/architecture judgment into one concise decision list.
4. Rank open PRs by merge risk and list ONLY the Medium/High-risk PRs that require my personal review today.
```