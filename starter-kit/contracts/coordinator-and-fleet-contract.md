# Coordinator, Single-Writer & Multi-Bot Fleet Contract

Synthesizes converged enterprise orchestration rules (Stripe Minions, Ramp Inspect, Uber, Spotify Honk, Google Cloud/Cambridge multi-agent data, and Anthropic prompt-caching guidance).

---

## 1. Default Topology: Single Writer + Deterministic Blueprint
Do **not** default to multi-writer agent swarms on coupled code changes (empirical data shows 1.7x–3x higher cost/latency and degraded cache hit rates with equal or lower accuracy).

Wrap **one optimized writer agent** inside a deterministic **Blueprint** (code-orchestrated state machine):
1. **Deterministic Setup:** Spin up pre-warmed ephemeral sandbox (gVisor/Firecracker, zero prod access, egress allowlisted), checkout branch `agent/<ticket-id>`, fetch ticket + canonical anchor.
2. **Contained LLM Step (Plan / Implement):** Single writer executes with fixed tool schemas and package-scoped fast checks.
3. **Deterministic Pre-Push Gate:** Auto-run formatter, package linter, typecheck, selective tests, and `scripts/ratchet-check.sh`.
4. **Deterministic Push & CI (Hard 2-Round Cap):** Push draft PR; wait for Tier-1 fast CI (<=2 min). Allow **at most 2 CI fix rounds**; on round 3 failure, halt and escalate to human with a validated Handoff Map.

---

## 2. The Only 4 Clean Multi-Agent Boundaries
Spawn additional bots or subagents **only** at these boundaries:
1. **Parallel Independent Tickets (Path-Locked):** Multiple single-writer workers running concurrently on **disjoint directory/build-graph partitions** (enforced by a path-lock table + GitHub Merge Queue). Never run two writers in the same package simultaneously.
2. **Blind Cross-Model Verification:** Harness (never the author bot) spawns a reviewer from a **different model family** that sees *only* `(task spec, diff, CI/runtime signals)`—**never the author's transcript**. Cap fix-review loops at **3 cycles**; label out-of-scope findings `[Pre-existing]`.
3. **Cheap Read-Only Subagents:** Dispatch smaller/cheaper models for log lookups, trace queries, PR status polling, and codebase scouting. **Never poll CI or PRs inside a frontier main session.**
4. **3-Word Domain Boundaries:** *"A new task is a skill. A new domain with its own memory is a bot."* Cap persistent fleet at **2–6 domain bots + 1 coordinator + 1 janitor/RSI bot**; spawn ephemeral workers for PR volume. Kill chatty bot-to-bot PR review threads.

---

## 3. Structural Anti-Embellishment Dispatch Contract (Coordinator -> Worker)
Coordinators **never write code** and **never summarize away user constraints**. Practitioner reports across Neon (`@NotRyanB`, `@DanbIsDanb`) and Opus (`@RossKovt`, `@jacob_dietle`) show prose anti-embellishment rules in `AGENTS.md` decay after 5–10 turns, and periodic reminder hooks fail once a single bad delegation poisons context. Even a 100-word free-text `note` field leaks prescriptive, misinformed instructions to workers.

Choose your enforcement mode by orchestrator design:

### Mode A: Fast Non-Investigating Coordinator (Recommended for Orca / High-Volume Fleets)
When your coordinator responds quickly and delegates investigation to workers, **do not trust prose rules**. Enforce structurally at the dispatch tool boundary:
1. **Block raw spawn/message CLI calls:** Require every delegation to pass `scripts/validate-dispatch.py` against `schemas/dispatch-envelope.schema.json`.
2. **No free-text note field when a user message exists:** Pass immutable `source_messages` (`message_id`, optional `paragraph_slices`, or a `readonly_brief_path` the coordinator cannot edit) so workers read verbatim user intent directly.
3. **Type-validated `refs` only:** Restrict pointers to validated `pr_url`, `diff_range`, `filepath`, `skill_path`, `issue_url`, or `commit_sha` entries (ban file-path instructions inside free text).
4. **Worker Handshake Checksum (`worker_checksum_required: true`):** Before editing code, the worker must restate the goal in one line citing the exact `source_messages` slice; if ambiguous, halt and ask the user directly (`direct_followup_to_user: true`) so the coordinator cannot rewrite clarifying answers.
5. **Automated Wakes Exception:** Only when `mode == "automated_wake"` (no user message exists) allow a bounded `wake_note` (<=80 words).

### Mode B: Deep-Intent Coordinator (Trade-Off Option per `@TndrewAing` / `@XQian_XQian`)
If you converse 1:1 with the coordinator so *it* owns intent interpretation (rather than acting as a fill-in-the-blank router):
- Run at maximum reasoning effort (`xhigh`), strip contradictory prose from `AGENTS.md`, compact early (<=400k), and re-inject the delegation skill automatically after every compaction.
- Accept that this trades away fast low-token routing; if bad delegations still occur, switch to Mode A.

### Stage Handoff Artifact (Required in Both Modes)
- Write/update `handoffs/<ticket-id>.json` conforming to `.ci/handoff-map.schema.json` + append-only event log `logs/<ticket-id>.jsonl`. **Disable auto-compaction** on multi-stage SWE lanes.

---

## 4. FinOps, Prompt-Caching & Hard Circuit Breakers
- **Prefix-Cache Stability (Target >=92% hit rate; alert <85%):**
  1. Static system prompt + fixed tool schemas (never inject timestamps or toggle MCP servers mid-session).
  2. Root `AGENTS.md` (~100 lines).
  3. Conversation turns (pass dynamic file/time updates inside user/tool messages only).
- **Never switch models mid-thread:** Switching frontier → cheap mid-conversation invalidates the prefix cache and costs *more* than staying on the frontier model. Use cheaper models only via fresh subagent handoffs.
- **Ban raw MCP bloat:** Never preload >30 raw MCP tool schemas or embed `.mcp.json` inside skills. Move repetitive deterministic flows into versioned CLI/gateway scripts.
- **Hard Circuit Breakers (per PR run):**
  - Wall-clock: **<=20 min**
  - Agent turns: **<=50 turns**
  - Cost cap: **$15 soft / $25 hard**
  - CI fix rounds: **<=2 rounds**
  - Global kill-switch flag checked before every sandbox launch.
