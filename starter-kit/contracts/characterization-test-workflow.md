# Characterization-Test-First + Human-Promotion Workflow

Use this workflow in **Yellow-zone** legacy modules with missing, flaky, or untrustworthy unit tests.

**Why this exists:** Agents excel at capturing what legacy code *currently does* (**"Is"**), but cannot distinguish a load-bearing customer contract from an accidental 2014 bug (**"Ought"**). Letting an agent approve its own characterization tests freezes bugs into permanent specs. The human's job is **Promotion**, not rubber-stamping.

---

## Phase 1 — Capture Current Behavior ("Is") [Agent]
```text
PHASE 1 (CAPTURE — DO NOT MODIFY PRODUCTION CODE):
1. Identify the target function, endpoint, or module boundary: <target>.
2. Enumerate 30–100 boundary inputs covering:
   - Normal / happy-path inputs
   - Empty, null/undefined, zero, negative, and max-bound values
   - Malformed payloads, duplicate keys, and partial state
   - Timezone, DST, currency rounding, and locale edges
   - Error/exception paths and observable side effects (DB writes, events emitted)
3. Write a characterization test suite named: <target>.characterization.test.<ext>
   that runs against UNMODIFIED production code and pins exact observed outputs.
4. Run the suite and confirm 100% pass against current production code.
5. Output a Markdown Promotion Table in the PR/handoff artifact:

| # | Case | Input Summary | Observed Output / Side Effect | Likely Contract vs. Quirk? | Code / Git Evidence |
|---|------|---------------|-------------------------------|----------------------------|---------------------|
| 1 | ...  | ...           | ...                           | Contract / Quirk / Unknown | file.ts:L42 (sha)   |

STOP HERE. Write handoff state to handoffs/<ticket-id>.json with exact_next_step =
"Human promotion of characterization table" and WAIT.
```

---

## Phase 2 — Human Promotion Gate ("Ought") [Domain Engineer]
A domain engineer reviews the Promotion Table and marks **every row** with one of three decisions:
- **`[PROMOTE]`** — Intentional business contract. Promote into a domain-named specification test (e.g., `wholesale_orders_round_half_up_to_nearest_cent`).
- **`[FLAG]`** — Known legacy quirk that downstream callers still rely on. Lock the behavior with an explicit comment (`// QUIRK(INC-412): downstream ERP expects null on qty <= 0`).
- **`[CHANGE]`** — Bug or obsolete behavior to change intentionally in this ticket (or split into a follow-up ticket).

> **Hard Rule:** An agent is **never** permitted to self-mark rows as `[PROMOTE]` or `[CHANGE]`.

---

## Phase 3 — Implement in Vertical Slices [Fresh Agent Session]
```text
PHASE 3 (IMPLEMENT — FRESH CONTEXT WINDOW):
1. Load ONLY the approved Promotion Table, canonical example file, and target files.
2. Convert [PROMOTE] cases into domain-named specification tests.
3. Keep [FLAG] cases locked with their explanatory QUIRK comments.
4. Update [CHANGE] test expectations to the approved new contract BEFORE editing code.
5. Implement the requested change in vertical slices (<300 LOC per PR) until:
   - All promoted specs and flagged quirk tests pass,
   - Selective + integration tests pass, and
   - Diff-scoped mutation check / blind cross-model review reports 0 high/critical issues.
```
