# x-agents

Practitioner-grounded research and operational blueprints for building fast, reliable, verifiable software engineering agent systems at scale (30–100+ PRs/week), synthesized from X practitioner threads, quote-tweet debates, primary engineering write-ups, and empirical studies.

## Documents

1. **[01 — Agent Efficiency & Multi-Bot SWE](research/01-agent-efficiency-and-multi-bot-swe.md)**
   Planning, specs, implementation, and verification loops without constant human multi-iteration handholding or monkey-patch sprawl; multi-bot topologies, 11-field JSON Handoff Maps vs. compaction, memory/skill hygiene, non-gameable self-improvement, and an agent-implementable blueprint.

2. **[02 — Agent Trust & Verification](research/02-agent-trust-and-verification.md)**
   A 5-layer verification stack going beyond generic verification-first philosophy: static/lint/filepath & Postgres zero-downtime migration gates, formal methods & agentic property-based testing, two-tier fast CI & per-PR ephemeral environments, blind cross-model review & merge-risk scoring, controlled canary SLO auto-rollbacks, and an agent-implementable verification blueprint.

3. **[03 — System Improvement Prompts Playbook](research/03-system-improvement-prompts.md)**
   Lifecycle-ordered, copy-pasteable prompts for planning/handoffs, bug & performance hunting, anti-slop code reviews, security/merge-risk & DB migration checks, architecture/golden-path locking, and token/cost & memory audits—tagged by provenance with source links and quote-tweet caveats.

4. **[04 — Enterprise-Scale Bot Best Practices](research/04-enterprise-scale-bot-best-practices.md)**
   Deep convergence playbook synthesized from 1,174 X posts, 282 quote tweets, and 34 primary engineering write-ups & empirical studies across 15+ enterprise orgs (OpenAI, Stripe, Ramp, Uber, Spotify, Shopify, Anthropic, Cloudflare, AWS Kiro, Google, Meta, Cursor, GitHub Copilot, Linear/Cal.com, Augment Code/SOC 2). Resolves 7 core enterprise tensions—orchestration topology, verification oracles, 6–12 month architectural entropy, skill/memory decay, review burnout & skill erosion, InfoSec/sandboxing/SOC 2 compliance, and prompt-caching/quadratic-CI FinOps—into a phased Day 1 → Month 6 rollout plan.

5. **[05 — Brownfield Agent-Based Development](research/05-brownfield-agent-development.md)**
   Dedicated deep dive on legacy/brownfield codebases (5–15+ years old) where greenfield playbooks and "dark factory" setups break down. Synthesized from 665 X posts, 66 quote tweets, 6 full X Articles, and 29 primary engineering write-ups & empirical papers (ETH Zurich SRI Lab, `arXiv:2608.28972`, Google Cloud SpannerCG, Shopify, Stripe, Spotify, Uber, Airbnb, ThoughtWorks/Martin Fowler, HumanLayer, Addy Osmani). Covers pattern contagion & monotonic ratchets, the 70/30 layered automation rule, the brownfield complexity cliff, characterization-test human promotion, two-lane exploration/editing, and 4 ready-to-drop brownfield agent contracts.

## Starter Kit (`starter-kit/`)

Ready-to-drop implementation of the converged contracts, schemas, CI guardrails, and maintenance routines from all five research documents—usable in both greenfield and brownfield repositories. See **[starter-kit/README.md](starter-kit/README.md)** for the 5-minute adoption guide.

- **`starter-kit/contracts/`** — Lean root `AGENTS.template.md` (<120 lines), `codebase-map.template.md`, Brownfield Scope-Lock & Chesterton's Fence contract, Characterization-Test + Human-Promotion workflow, and Single-Writer / Multi-Bot Fleet contract.
- **`starter-kit/schemas/`** — Draft 2020-12 JSON Schemas + validated examples for the **11-field Handoff Map** (replacing silent context compaction) and **Structural Ref-Only Dispatch Envelope**, plus machine-readable Tier 0–3 `risk-tiers.yaml`.
- **`starter-kit/ci/`** — Drop-in GitHub Actions `agent-guardrails.yml` (config/test tamper-proofing, `.mcp.json` ban in skills, monotonic ratchet, handoff & dispatch validation), runnable `scripts/ratchet-check.sh`, `scripts/validate-handoff.py`, `scripts/validate-dispatch.py`, `scripts/chesterton-fence-check.sh`, `ratchet-baseline.example.json`, and `CODEOWNERS.template`.
- **`starter-kit/routines/`** — 4-hour/weekly/quarterly memory & skill pruning protocol, daily garbage-collection & doc-gardening agent spec, brownfield regression-history-to-CI check mining (`regression-to-ci-checks.md`), and anti-vanity `kpi-scorecard.yaml`.
