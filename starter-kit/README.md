# x-agents Starter Kit

Drop-in operational contracts, schemas, deterministic CI guardrails, and maintenance routines distilled from [`research/01`–`05`](../README.md). Designed for teams running **30–100+ agent PRs/week** across greenfield and brownfield repositories—without prompt bloat, monkey-patch sprawl, or review collapse.

---

## 5-Minute Adoption Guide

### Step 1 — Classify Your Repo & Blast-Radius Zones
Before turning on autonomous loops, map your codebase into three zones in [`schemas/risk-tiers.yaml`](schemas/risk-tiers.yaml) and [`contracts/AGENTS.template.md`](contracts/AGENTS.template.md):

| Zone | Typical Scope | Default Autonomy |
| --- | --- | --- |
| **Green** (Tier 0–1) | Isolated modules, modern conventions, fast/reliable tests, docs | Autonomous single-writer loops + fast CI + Merge Queue auto-merge (Tier 0) or light review |
| **Yellow** (Tier 2) | Mixed legacy/modern code, partial tests, shared business logic | Two-Lane split (read-only archaeology → fresh edit session) + Characterization Tests + Human Promotion + independent `CODEOWNERS` |
| **Red** (Tier 3) | Auth/IAM, billing/payments, DB migrations, CI/harness configs, `CODEOWNERS` | Mandatory Plan-Before-Code / Program Design approval + Draft PR only + 2 approvals (Domain Staff + Security/DBA) |

### Step 2 — Drop In Files by Rollout Phase

#### Phase 1: Containment & Foundations (Day 1 — Mandatory)
| File | Copy To | Purpose |
| --- | --- | --- |
| [`contracts/AGENTS.template.md`](contracts/AGENTS.template.md) | `AGENTS.md` (or `CLAUDE.md`) | Ultra-lean (<120 lines) root contract: code-over-docs tie-breaker, canonical anchors, abort/escalate escape hatch |
| [`ci/agent-guardrails.yml`](ci/agent-guardrails.yml) | `.github/workflows/agent-guardrails.yml` | Tamper-proofing (blocks agent edits to lint/CI/test configs), bans `.mcp.json` in skills, runs ratchets & handoff validation |
| [`ci/CODEOWNERS.template`](ci/CODEOWNERS.template) | `.github/CODEOWNERS` | Enforces independent human review on Yellow/Red zones and guardrail files |
| [`ci/scripts/ratchet-check.sh`](ci/scripts/ratchet-check.sh) + [`ci/ratchet-baseline.example.json`](ci/ratchet-baseline.example.json) | `scripts/ratchet-check.sh` + `.ci/ratchet-baseline.json` | Monotonic ratchets: freezes legacy debt at today's count so agents can never add new violations (mandatory for brownfield) |
| [`schemas/risk-tiers.yaml`](schemas/risk-tiers.yaml) | `.ci/risk-tiers.yaml` | Machine-readable Tier 0–3 path policies, gates, and rollback rules |

#### Phase 2: Reliable Handoffs, Brownfield Safety & Multi-Bot Boundaries (Weeks 2–6)
| File | Copy To | Purpose |
| --- | --- | --- |
| [`schemas/handoff-map.schema.json`](schemas/handoff-map.schema.json) + [`ci/scripts/validate-handoff.py`](ci/scripts/validate-handoff.py) | `.ci/handoff-map.schema.json` + `scripts/validate-handoff.py` | Replaces silent context compaction with a validated 11-field JSON Handoff Map |
| [`schemas/dispatch-envelope.schema.json`](schemas/dispatch-envelope.schema.json) + [`ci/scripts/validate-dispatch.py`](ci/scripts/validate-dispatch.py) | `.ci/dispatch-envelope.schema.json` + `scripts/validate-dispatch.py` | Structural ref-only dispatch envelope blocking coordinator instruction drift (immutable user-message slices + regex-validated refs) |
| [`contracts/coordinator-and-fleet-contract.md`](contracts/coordinator-and-fleet-contract.md) | Coordinator/orchestrator skill | Single-writer + deterministic Blueprints, structural Mode A / deep-intent Mode B dispatch, 2-CI-round cap, prompt-cache hygiene |
| [`contracts/codebase-map.template.md`](contracts/codebase-map.template.md) | `docs/codebase-map.md` | Documents what static reading gets wrong: misnomer dirs, deprecated graveyard, invisible DI/DB indirection *(brownfield)* |
| [`contracts/brownfield-scope-lock.md`](contracts/brownfield-scope-lock.md) + [`ci/scripts/chesterton-fence-check.sh`](ci/scripts/chesterton-fence-check.sh) | Yellow/Red-zone agent skill + `scripts/chesterton-fence-check.sh` | Prevents legacy flaw contagion, boy-scout diff sprawl, and blind deletion of incident workarounds *(brownfield)* |
| [`contracts/characterization-test-workflow.md`](contracts/characterization-test-workflow.md) | Yellow-zone testing skill | Captures current legacy behavior ("Is") and forces human promotion to specs ("Ought") *(brownfield)* |

#### Phase 3: Anti-Rot Maintenance & Enterprise Telemetry (Months 2–6 — Optional at Day 1, Mandatory at >30 PRs/week)
| File | Use | Purpose |
| --- | --- | --- |
| [`routines/memory-and-skill-pruning.md`](routines/memory-and-skill-pruning.md) | Scheduled 4h / weekly / quarterly bot routine | Purges skill-overlapping memory, runs quarterly blinded ablation audits, converts blocked PRs into regression evals |
| [`routines/daily-garbage-collection.md`](routines/daily-garbage-collection.md) | Daily background cleanup agent | Bounded, deterministic PRs fighting 6–12 month duplication/slop compounding and stale docs |
| [`routines/regression-to-ci-checks.md`](routines/regression-to-ci-checks.md) | Pre-edit brownfield / monthly routine | Mines historical fix commits into structural type/lint/AST checks with a hard anti-overfitting gate (no repo-specific identifiers) |
| [`routines/kpi-scorecard.yaml`](routines/kpi-scorecard.yaml) | Weekly engineering dashboard / CI telemetry | Tracks surviving PRs, 14-day revert rate, diff-scoped mutation kill rate, and prompt-cache hit rate (kills vanity metrics) |

---

## Greenfield vs. Brownfield Quick Matrix

- **Greenfield repo:** Start with `AGENTS.template.md`, `agent-guardrails.yml`, `CODEOWNERS.template`, `risk-tiers.yaml`, `handoff-map.schema.json`, `coordinator-and-fleet-contract.md`, and `daily-garbage-collection.md` (preventing greenfield → brownfield decay in 3–6 months).
- **Brownfield repo (5–15+ yrs old):** Add `ratchet-check.sh` + `.ci/ratchet-baseline.json`, `codebase-map.template.md`, `brownfield-scope-lock.md`, `chesterton-fence-check.sh`, `characterization-test-workflow.md`, and `routines/regression-to-ci-checks.md` on Day 1 before letting bots open autonomous PRs.

---

## Local Verification Commands

```bash
# Validate the example 11-field Handoff Map against the JSON Schema
python3 starter-kit/ci/scripts/validate-handoff.py \
  starter-kit/schemas/handoff-map.example.json \
  starter-kit/schemas/handoff-map.schema.json

# Validate the example Ref-Only Dispatch Envelope
python3 starter-kit/ci/scripts/validate-dispatch.py \
  starter-kit/schemas/dispatch-envelope.example.json

# Run the monotonic ratchet check against a baseline
starter-kit/ci/scripts/ratchet-check.sh \
  --baseline starter-kit/ci/ratchet-baseline.example.json \
  --root .

# Run git-archaeology before modifying strange legacy code
starter-kit/ci/scripts/chesterton-fence-check.sh --symbol "legacy_fallback"
```
