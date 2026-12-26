# Agent Efficiency & Multi-Bot Software Engineering (30–50+ PRs/Week)

> **Research Basis**: Consolidated from 58 relevant X bookmarks saved by `@akku_codes` (Oct 27 – Dec 26, 2026; 96 in window, 33 off-topic and 5 no-name/small-vendor tools excluded), bookmark image extractions (`@leodev`, `@vineerpasam`), 405 quote tweets, and targeted practitioner postmortems on handoff schemas, high-velocity agent CI, and multi-bot operations. Non-English sources (Chinese, Japanese, Korean, Spanish, Portuguese) are translated and linked to their originals.

---

## 1. Core Principles & What to Strip Out First

Before adding bots, rules, or review stages, practitioners running 30–170+ PRs/week agree on one prerequisite: **strip out legacy scaffolding built for older models.** Most multi-iteration human handholding comes from over-constrained harnesses, stale prose rules, and polluted coordinator context—not weak models.

### What Actually Hurts Frontier Models (Empirically Measured)
- **Oversized system prompts**: Anthropic's Claude Code team removed **>80% of its system prompt** for Opus 5 / Fable 5 with zero loss on coding evals ([Lance Martin, *Unhobbling Agent Harnesses*](https://claude.dev/blog/unhobbling-agent-harnesses/), [post](https://x.com/ClaudeDevs/status/2130198015778074795)).
- **Per-stage intermediate review loops**: Having a reviewer check every tool call or intermediate build stage raised cost **+89%** with zero accuracy improvement. Replace per-stage gates with a **single work-completion check** (e.g., `/goal` or final verification) ([*Unhobbling Agent Harnesses*](https://claude.dev/blog/unhobbling-agent-harnesses/)).
- **"Double-check your work" verification rituals**: Injecting explicit re-check rituals on Opus 5.5 raised cost **+23%** with zero gain because frontier models verify natively when given real tools ([*Unhobbling Agent Harnesses*](https://claude.dev/blog/unhobbling-agent-harnesses/)).
- **ALL-CAPS directives (`IMPORTANT`, `MUST`)**: Leftover shouting in `CLAUDE.md` / `AGENTS.md` **over-triggers and derails** Opus 5.6 / Sonnet 5.6; rewrite in plain prose with a *why*, or convert to deterministic deny rules, hooks, or CI checks ([Lydia Hallie, *Rethinking Claude Code Best Practices*](https://claude.dev/blog/rethinking-claude-code-best-practices/); [QT by `@takitak7_` (ja)](https://x.com/takitak7_/status/2136641020888838202)).
- **Rigid custom orchestration over general tools**: In Anthropic's Fermat's Last Theorem formalization, replacing a custom orchestrator (`Prove2Me`) with **git + a shared SQL database** let a 1,000-agent team finish faster using **1/3 the output tokens** ([*Unhobbling Agent Harnesses*](https://claude.dev/blog/unhobbling-agent-harnesses/)).
- **Codebase context poison**: Agents follow existing repo patterns over `AGENTS.md` rules (`@muratcan`: [post](https://x.com/muratcan/status/2132622279150321941)). If early subagents ship bandaid patches, those patches become **few-shot examples** for every subsequent agent. Similarly, Will Larson (`@Lethain`) had to purge stale Notion docs and move infra/config into repos (Terraform) before scaling past 40 PRs/week ([*Shipping 100+ PRs in a Week*](https://lethain.com/passing-100-prs-in-a-week/)).

---

## 2. End-to-End Stage Design: Planning -> Spec -> Implementation -> Verification

To eliminate endless human back-and-forth at every stage while keeping code clean and free of monkey-patches, structure the four stages around **front-loaded clarity, precise engineering vocabulary, and deterministic code guardrails**:

### Stage A — Planning (Catch Intent Mismatches in 1 Turn)
1. **Force 3–4 options side-by-side (including status quo)**: Orca CEO Jinjing Liang (`@JinjingLiang`) enforces a non-negotiable rule on her design bot—every proposal must show **3–4 options side-by-side, with status quo counted as one option**; single-option proposals are forbidden ([`@sunyuzheng` live summary (zh)](https://x.com/sunyuzheng/status/2134418570889351257)).
2. **Brain-dump + "restate in your own words"**: Lauren Tan (`@poteto`) voice-dumps context and requires `/sharpen` + `/in-your-own-words` before any code is written ([post 1](https://x.com/poteto/status/2116576229319233596), [post 2](https://x.com/poteto/status/2111133080526495985)).
3. **Prototype instead of deferring**: Instruct planning agents to *"answer open questions with prototyping rather than defer to me, and back the plan with real data"* ([`@poteto`](https://x.com/poteto/status/2111133080526495985)).
4. **Use precise engineering vocabulary**: Both `@poteto` ([post](https://x.com/poteto/status/2128172692582817947)) and `@vineerpasam` ([bookmark image cards #46 & #48](https://x.com/vineerpasam/status/2128536866387636702)) emphasize naming exact systems concepts instead of vague requests—e.g., *"make the payment endpoint idempotent with an idempotency key"* instead of *"handle errors"*, and *"invariant: total always equals the sum of item prices; assert it after every change"* instead of *"update the order total."*

### Stage B — Spec & Task Dispatch (Stop Coordinator Corruption)
- **The Orca Coordinator failure mode**: `@I_am_oil_oil` documented that Orca Coordinator Bots embellish specs with stale memory and turn casual remarks (*"too many small tags"*) into hard mandates (*"ultra-minimalist whitespace"*). Because Workers prioritize the Bot's spec over workspace `SKILL.md`, Workers bypass skills and drift ([post (zh)](https://x.com/I_am_oil_oil/status/2136730646139842960)). `@StarArk_Tech` reported the exact same failure: *"Our manager agent writes work orders that are too tight"* ([QT](https://x.com/StarArk_Tech/status/2133228228169048530)).
- **The fix (balanced with `@CxxJ31`'s pushback)**: Pass **verbatim user intent, exact `SKILL.md` paths, explicit invariants, and hard boundaries**—forbidding the Coordinator from injecting conflicting memory or micromanaging implementation steps. Treat sub-agents as equally capable engineers (*"don't treat sub-agents like idiots"* — [`@CxxJ31` QT (zh)](https://x.com/CxxJ31/status/2136765219338965316)).
- **Give the full spec to the merger, not every worker**: `@sermakarevich` notes that *"the node that merges results needs the full specification; the workers do not, and asking workers to report conflicts added nothing"* ([article](https://x.com/sermakarevich/status/2118644253723066368)).

### Stage C — Implementation (Prevent Monkey-Patches & Library Re-Invention)
- **Turn every bug into a lint rule, and ban comments**: Landing ~1,150 PRs in 4 days, `@poteto` converted every discovered bug into a lint rule, **banned all code comments via lint** (*"nuance tends to lead to slop"* — [QT by `@AIDuckLabs`](https://x.com/AIDuckLabs/status/2136759957118681233); agents abuse comments/Markdown as excuses to defer real fixes — [`@uehaj` (ja)](https://x.com/uehaj/status/2121858342650106239)), and encoded constraints into filepaths (e.g., `*.hot.ts` lint-banning allocations) ([post](https://x.com/poteto/status/2116958927966089502)).
- **Fight code bloat explicitly**: `@Vtrivedy10` uses `principle-subtract-before-you-add`, `principle-redesign-from-first-principles`, `principle-attack-the-premise`, and `/theory-of-mind` to stop agents from recreating existing libraries from scratch (citing `@dexhorthy`) or leaving backwards-compatibility slop ([post 1](https://x.com/Vtrivedy10/status/2127630607953821746), [post 2](https://x.com/Vtrivedy10/status/2128146776066601372)).
- **Check package layering & abstraction altitude**: `@tantaman` enforces a non-inverting package layer graph ([post](https://x.com/tantaman/status/2135392044642365885)), and `@arunkumar_9t2` runs altitude reviews via `/simplify` ([QT](https://x.com/arunkumar_9t2/status/2135440244065583468))—while heeding `@joonaslindholmm`'s warning not to over-layer into DTO/mapper boilerplate ([QT](https://x.com/joonaslindholmm/status/2135462158674629033)).
- **One canonical path**: `@KingBootoshi` deletes duplicate helpers on golden paths and fails CI on lint-disable comments, skipped tests, and bypass flags ([post](https://x.com/KingBootoshi/status/2129532783521616088)).

### Stage D — Completion Verification & Handoff
- Hand the agent the **full problem + runnable completion check** ([Addy Osmani](https://claude.dev/blog/getting-the-most-out-of-opus-5-6)), run a single completion verification pass rather than per-step gating, and separate the author from the verifier (full verification stack in `02-agent-trust-and-verification.md`).

---

## 3. Multi-Bot Fleet Topology for 30–50 PRs/Week

### How Many Persistent Bots Do You Actually Need?
High-throughput practitioners run **2 to 8 persistent domain-owning bots**—never dozens—and let them spawn ephemeral cloud workers/subagents:

| Team / Practitioner | Persistent Bots | Ephemeral Workers / Scale | Topology & Lessons Learned | Source |
| :--- | :--- | :--- | :--- | :--- |
| **Lingxi Li (Grok Bot)** | **6 bots** | **200+ cloud agents** | 5 domain-owning engineer bots + 1 ops bot (*Jenny*) that never writes code. Unattended 5 a.m. standup. | [`@m4lkxx`](https://x.com/m4lkxx/status/2115717724043112448) |
| **Jinjing Liang (Orca CEO, 5-person team)** | Role/member bots + hourly audit bot | **400 -> ~100 AIs** | 1 model writes code; multi-model parallelism (Fable + Astra + Neon + Opus) reserved *only* for hard design & final pre-merge checks. Hourly post-merge bot assigns regressions directly to the author's bot. | [`@sunyuzheng` (zh)](https://x.com/sunyuzheng/status/2134418570889351257) |
| **Lauren Tan (`@poteto`)** | **2 Team Bots** (*sandcastle* + *poteto*) | **10+ fuzz agents/cut**; 2,000+ PRs/mo | *sandcastle* cuts releases & runs fuzz/chaos-monkey swarms; `@mentions` *poteto* to spin up Cursor Projects for fixes. | [post 1](https://x.com/poteto/status/2116576229319233596), [post 2](https://x.com/poteto/status/2107527180263829827) |
| **`@Ytsfred_Builds` (Orca)** | **1 -> 8 -> 7 bots** | Solo builder | Split by **domain with distinct memory**, not fake org-chart roles (Claude PRD / Gemini FE / GPT BE burned quota). Uses `ahang008.review-board` plugin to track pending reviews. | [article (zh)](https://x.com/Ytsfred_Builds/status/2135614774771863815) |
| **`@weipanux` (Orca + Linear)** | Chief of Staff + 1 Lead/project | Mobile-first | Chief of Staff dispatches to Project Leads; **every handoff is a Linear ticket**. | [post](https://x.com/weipanux/status/2131838928208568634) |
| **`@javicerodriguez` (Orca Groups)** | **6 bots** (4 in Eng Group) | Multi-project | Tiered models: Haiku 5.5 Med (Assistant, Daily Reporter), Opus 5.5 High (PO), Opus 5.5 Med (Dev), Sonnet 5.5 Med (QA, Reviewer). | [post (es)](https://x.com/javicerodriguez/status/2134107222040776757) |

### Hard Rules for Bot Boundaries & Preventing Bot-to-Bot Quota Burn
1. **The 3-Word Domain Rule** (Kevin Niparko via `@m4lkxx`): *"A new task is a skill. A new domain with its own memory is a bot. If you cannot name the domain in three words, you do not need another bot yet."* ([article](https://x.com/m4lkxx/status/2115717724043112448))
2. **Kill chatty PR-review bots**: `@austindixson_` lost **28% of his monthly quota** to one PR-review bot talking to his other bots (only 2% talking to him). Replacing that bot with `/create-verification-skill` let each engineer bot prove its own PR against the real app ([QT](https://x.com/austindixson_/status/2116565658397766019)).
3. **Cap author-reviewer cycles**: Anthropic saw a single CLI PR cycle **50+ times overnight** between agent author and reviewer (~59% pre-existing noise). Always cap automated fix-review loops (e.g., max 2–3 cycles before escalating to human) ([QT on Addy Osmani](https://x.com/grok/status/2129574426622521626)).
4. **Move off laptop above ~30–40 PRs/week**: Will Larson found local loops lose track of tasks and drown in rebase/CI grooming; an event-driven cloud harness + a daily **`/my-open-work` triage skill** was the unlock to 100+ PRs/week ([*Shipping 100+ PRs in a Week*](https://lethain.com/passing-100-prs-in-a-week/)). Track **30-day PR survival rate**, not raw merge count (`@LiuJunJie` saw 31% of 1,400 agent PRs reverted/rewritten in 6 weeks, mostly duplicate fixes: [QT](https://x.com/LiuJunJie/status/2135607236617744852)).
5. **Tier models by cognitive load**: `@kunchenguid` cut first-mate costs **38%** switching Opus 5.5 -> Sonnet 5.6 (+5s/turn, better proactive intent) ([post](https://x.com/kunchenguid/status/2135985244704796700)); `@neil_xbt` noted Fable 5.2 costs 2x Opus 5.6 and should be reserved only for its target tasks ([QT](https://x.com/neil_xbt/status/2136480083518861556)).

---

## 4. Context, Handoff Maps & Memory Hygiene

### Compaction vs. Structured Handoff Maps (Practitioner Verdict)
Multiple practitioners independently dropped compaction for long multi-agent SWE runs:
- **Real failure postmortem (`@akshdeeps_001`, Dec 26, 2026)**: After upgrading to Opus 5.6 without updating `autoCompactWindow`, their multi-lane Claude Code workflow hit **29 compactions in 4 days** (at 370k tokens). Every compaction erased chat-only habits; worse, to stay under a size cap, the agent **truncated 45 lines of the memory index mid-sentence**—literally deleting `"never touch other lanes' live repos"`—and spawned rogue handoff files. **The one artifact that survived 100% intact was the append-only handoff log** (all 143 line references remained valid) ([post](https://x.com/akshdeeps_001/status/2136719859077800005)).
- **Orca compaction drift (`@aguming_`, ko)**: Traced Orca Bot sudden drift directly to compaction making the Bot over-react to only the immediate last turn ([QT](https://x.com/aguming_/status/2136782225014485378)).
- **Handoff + History > Compaction**: `@badlogicgames` ([post](https://x.com/badlogicgames/status/2128557504137146501)) and `@fitchmultz` ([`pi-posthorse`](https://github.com/fitchmultz/pi-posthorse), [post](https://x.com/fitchmultz/status/2128608710608183360)) haven't used compaction in months. `@trashman_sr` stated the key distinction: **"A handoff with a map beats a summary. A summary guesses what the next session will need. A map shows where everything is in the old session, so the next session can get exactly what it needs, when it needs it"** ([QT](https://x.com/trashman_sr/status/2128611659648561290)).
- **Head-to-head comparison ([Raggie Code, *Context Compaction vs. Agent Handover*](https://raggiecode.com/blog/context-compaction-vs-handover))**:
  - *Use Compaction only for*: read-only exploration, single-file edits, or short tasks fitting in <=2–3 context windows.
  - *Use Structured Handover for*: multi-stage SWE tasks (Planning -> Spec -> Implementation -> Verification) where silent goal drift, forgotten constraints, or repeating failed attempts causes expensive rework. Handover failures are **visible** (an empty schema field); compaction failures are **invisible** (silently dropped constraints).

### Concrete Handoff Artifact Schema (Between Stages or Bots)
Synthesizing [Raggie Code](https://raggiecode.com/blog/context-compaction-vs-handover), [`@sermakarevich`](https://x.com/sermakarevich/status/2118644253723066368) ("structured beats prose, and a re-readable file beats both"), [`@trashman_sr`](https://x.com/trashman_sr/status/2128611659648561290), and [`@akshdeeps_001`](https://x.com/akshdeeps_001/status/2136719859077800005), every stage handoff writes a **re-readable JSON/Markdown file** (backed by an append-only event log or Linear ticket) with these mandatory fields:

```json
{
  "handoff_id": "linear-ENG-412-stage-impl",
  "original_goal": "Immutable verbatim user goal (NEVER rewritten across handoffs)",
  "hard_constraints_and_invariants": ["List of non-negotiable rules & invariants"],
  "skill_paths": ["path/to/SKILL.md"],
  "decisions_made": [{"decision": "...", "rationale": "...", "alternatives_rejected": []}],
  "changes_applied": [{"file": "...", "summary": "...", "commit_sha": "..."}],
  "verification_evidence": [{"command": "...", "exit_code": 0, "artifact_path": "..."}],
  "errors_and_failed_attempts": ["Exact errors hit so next agent does NOT repeat them"],
  "things_not_to_repeat": ["Dead ends explicitly ruled out"],
  "session_map": {"append_only_log": "logs/ENG-412.jsonl", "key_line_ranges": ["L14-L48"]},
  "exact_next_step": "Single concrete action for the receiving stage/bot"
}
```

### Preventing Memory, Rule & Skill Bloat (and Stopping 75–88% Re-Read Leaks)
1. **Stop re-read token leaks**: `@m4lkxx` found **75%–88% of Grok Bot tokens went to re-reading old chat history** during frequent empty routine wakes ([article](https://x.com/m4lkxx/status/2115717724043112448)). Cap scheduled routines at **hourly max**, filter subscription events first, and move deterministic steps into scripts ([`@poteto`](https://x.com/poteto/status/2116580481236115933)).
2. **3-Stage Lazy Skill Loading ([`@UberEng`, 5,000+ skills / 1M invocations/mo](https://x.com/UberEng/status/2120222611070500864))**:
   - *Always loaded*: skill name + description only (~100 tokens).
   - *Loaded on invocation*: `SKILL.md` body, strictly **<500 lines**.
   - *Loaded on demand*: scripts & reference files only at the step that needs them.
   - Organize in one Git repo across 3 tiers: **Domain** (1 peer review) -> **Core** (platform reviewed) -> **Always-on** (~100 core skills).
3. **Immutable Event Log + SQL Queries ("Bitter Lesson for Agent Memory")**: `@arjunkmrm` showed that deferring compression to query time—having agents run SQL queries over an immutable event log with derived views—beats eager compression/"dreaming" and scales with model intelligence ([post](https://x.com/arjunkmrm/status/2128150195246661867)).
4. **Scheduled Memory Janitor + General-Rule Test**:
   - Put durable rules in **Bot Description / repo lints**, never only in chat memory (`@m4lkxx`: *"write the general rule, not the story—would it make sense to someone who wasn't there?"*).
   - Run a **4-hour scheduled Secretary/Janitor Bot** (`@I_am_oil_oil`: [post (zh)](https://x.com/I_am_oil_oil/status/2136730646139842960)) that deletes memory entries overlapping with `SKILL.md`, flags conflicting rules, and **never truncates rules mid-sentence** (require explicit diff + approval or append-only archival).
   - Run `/doctor prompt-audit` (`@ClaudeDevs`: [post](https://x.com/ClaudeDevs/status/2135116572239057194)) and a 0–10 skill audit (`@kloss_xyz`: [post](https://x.com/kloss_xyz/status/2116602089166319806)) on every model upgrade.
5. **Swarm-scale context (>100 agents)**: Broadcast kills KV-cache; `@IshaanGoyal05` gives each agent a personalized async-classified **"For You" feed** ([post](https://x.com/IshaanGoyal05/status/2130821580427243916)). For human visibility, maintain a **`/human` folder** updated by agents ([`@leodev` / `@trq212` QT](https://x.com/leodev/status/2136159980818760146)).

---

## 5. Non-Gameable Self-Improvement Loops

### Capture Friction Off the Hot Path
- **Verbatim `@leodev` / `@kentcdodds` pattern** (extracted from bookmark image [#11](https://x.com/leodev/status/2136084230514016266)): After finishing a task, each agent gets **at most 2 complaints** about what slowed it down (flaky tests, broken scripts, stale docs), files each as an issue with repro + cost, **does not fix it mid-task**, and a nightly job clusters complaints and opens PRs (risky ones wait for human approval). `@GauravAlbal` confirmed keeping complaints **off the hot path** prevents mid-task yak-shaving ([QT](https://x.com/GauravAlbal/status/2136198065459737009)). Will Larson uses a `distress` tool for the same loop ([article](https://lethain.com/passing-100-prs-in-a-week/)).
- **Meta-bot cadence** (`@sovyre` / `@0xRafy` summarizing Lauren Tan): Weekly RSI bot proposes fixes to recurring human corrections; Memory Janitor removes conflicting rules; Workflow Builder drafts skills from repeated tasks ([post](https://x.com/sovyre/status/2135878150525428151), [guide](https://x.com/0xRafy/status/2133971218634035204)).

### Four Structural Defenses Against Reward Hacking & Gaming
1. **The Hidden Grader (`@sermakarevich`)**: *"The working node must not see the grader's criteria, data, or existence, or it optimises for them."* Keep holdout eval prompts and scoring rubrics completely outside the worker's workspace and context ([article](https://x.com/sermakarevich/status/2118644253723066368)).
2. **Harness-Assigned, Transcript-Blind Reviewers (`@sermakarevich`)**: Never let the author bot spawn or choose its own reviewer. The harness assigns an independent reviewer (ideally a different model family) that sees **only the diff, task spec, and external CI/runtime signals—never the author's transcript**.
3. **Blinded Ablation Evals + Pre-Registered Prune Rules (`@poteto` & `@UberEng`)**: Before merging any new rule or skill, run 3 isolated replicates on clean commits (A: new rules vs. B: domain-only vs. C: minimal), strip branch names/SHAs/notes, grade with a separate judge + probe tests, and **auto-delete anything that fails a pre-registered threshold** (e.g., median must beat baseline by >=2 points) ([`@poteto`](https://x.com/poteto/status/2128595523787431957), [`@UberEng`](https://x.com/UberEng/status/2120222611070500864)).
4. **Immutable Guard Paths + Negative Proofs (`@KingBootoshi`)**: Mark linter configs, CI workflows, and eval harnesses as protected paths; fail CI on any skip/disable flag; require a **broken config per spec that MUST fail** so no check can pass vacuously ([post](https://x.com/KingBootoshi/status/2129532783521616088)).

---

## 6. Agent-Implementable Blueprint (Hand Directly to Your Bots)

You do not need hand-written `SOUL.md` templates to deploy this—hand your agents the concrete behavioral contract below and have them generate and wire up the configs, skills, schemas, and cron jobs:

1. **Fleet Layout (5–6 Persistent Bots + Ephemeral Workers)**:
   - `coordinator` (Chief of Staff / Ops — never writes code; dispatches verbatim intent + `SKILL.md` paths + hard boundaries; creates Linear tickets for every handoff).
   - `domain-eng-{1..3}` (3 domain-owning bots, each named in <=3 words with isolated memory; spawns ephemeral cloud workers per PR).
   - `release-qa` (cuts releases, runs verification/fuzz swarms, triggers post-merge hourly audit).
   - `janitor-rsi` (scheduled every 4h for memory dedup/conflict cleanup; nightly complaint clustering; weekly blinded skill ablation).
2. **File & Memory Separation Contract**:
   - `AGENTS.md`: <=150 lines; points to Golden Path Registry, ADRs, verification commands, and Skill index. Zero prose rules that can be a lint/type/CI check.
   - `skills/<name>/SKILL.md`: 3-stage lazy format (<100-token frontmatter description, <500-line body with numbered steps + verification command + error-recovery table where "try again" is banned, scripts loaded on demand).
   - `handoffs/<ticket-id>.json` + `logs/<ticket-id>.jsonl`: Append-only event log + structured JSON handoff map (11 fields above); **disable auto-compaction** for multi-stage SWE lanes or pin per-model `autoCompactWindow`.
   - `MEMORY`: General rules only (must pass the "makes sense to someone who wasn't there" test); zero overlap with `SKILL.md`; never auto-truncate mid-sentence.
3. **Cadences & Hard Limits**:
   - Scheduled routines: **>=1 hour minimum interval** (4h for memory janitor, daily `/my-open-work` triage, nightly complaint-to-PR clustering, weekly blinded skill ablation, per-model-upgrade `/doctor prompt-audit`).
   - Automated fix-review loops: **hard cap at 3 cycles** -> escalate to human with handoff map.
   - Track weekly **30-day PR survival rate** alongside merge count; revert rate is the primary guardrail.

---

## 7. Quote-Tweet Pushback & Failure Modes Index

| Failure Mode / Pushback | Practitioner Source | Operational Takeaway |
| :--- | :--- | :--- |
| **31% of 1,400 agent PRs reverted/rewritten in 6 wks** (mostly duplicate fixes) | [`@LiuJunJie`](https://x.com/LiuJunJie/status/2135607236617744852) | Track 30-day PR survival & deduplicate open issues, not just PRs/week. |
| **50+ overnight author-reviewer cycles** (~59% pre-existing issues) | [`@grok` on `@addyosmani`](https://x.com/grok/status/2129574426622521626) | Cap review cycles and separate `[Pre-existing]` from PR-introduced bugs. |
| **28% of monthly quota burned on bot-to-bot review chatter** | [`@austindixson_`](https://x.com/austindixson_/status/2116565658397766019) | Replace chatty review bots with runnable verification skills. |
| **29 compactions in 4 days truncated 45 rule lines mid-sentence** | [`@akshdeeps_001`](https://x.com/akshdeeps_001/status/2136719859077800005) | Use append-only handoff logs + structured handoff maps; pin per-model context settings. |
| **Coordinator bots over-specify & override `SKILL.md`** | [`@I_am_oil_oil`](https://x.com/I_am_oil_oil/status/2136730646139842960), [`@StarArk_Tech`](https://x.com/StarArk_Tech/status/2133228228169048530), [`@CxxJ31`](https://x.com/CxxJ31/status/2136765219338965316) | Relay verbatim intent + Skill paths + boundaries; don't treat Workers like idiots. |
| **ALL-CAPS `IMPORTANT`/`MUST` derail Opus 5.6 / Sonnet 5.6** | [`@takitak7_`](https://x.com/takitak7_/status/2136641020888838202) | Run `/doctor prompt-audit` on every model upgrade. |
| **Over-layering creates DTO/mapper boilerplate** | [`@joonaslindholmm`](https://x.com/joonaslindholmm/status/2135462158674629033) | Enforce package-graph non-inversion without adding ceremonial abstraction layers. |
| **Don't blindly copy others' harness benchmarks** | [`@swolfsecurity`](https://x.com/swolfsecurity/status/2133982675073446307) | Run blinded ablations on *your* repo before deleting or adding harness structure. |