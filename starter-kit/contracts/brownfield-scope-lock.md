# Brownfield Scope-Lock, Anti-Pattern-Contagion & Chesterton's Fence Contract

Drop this contract into your Yellow/Red-zone agent skill or pre-edit prompt for any legacy/mixed-era repository. It directly counters:
- **Convention inversion & vulnerability contagion** (agents copying nearby legacy flaws 76.5% of the time in brownfield repos),
- **Chesterton's Fence regressions** (deleting undocumented incident workarounds that look like dead code), and
- **Unsolicited "boy scout" diff sprawl** (breaking human review with unrelated cleanups).

---

## 1. Two-Lane Split (Mandatory in Yellow & Red Zones)
Never explore a large legacy module and edit it in the same saturated context window:
1. **Lane 1 — Read-Only Archaeology:** Use structural tools (LSP references, `ast-grep`, `docs/codebase-map.md`, and `scripts/chesterton-fence-check.sh`) to write a short, cited memo (`docs/research/<ticket-id>-map.md`) listing exact entry points, callers, invariants, live vs. dead files, and git-history findings.
2. **Lane 2 — Fresh Editing Session:** Start a **clean session** loading only: (a) the comprehension memo, (b) **one canonical example file** from `docs/codebase-map.md`, and (c) the target files.

---

## 2. Brownfield Scope-Lock & Anti-Pattern-Contagion Rules
```text
BROWNFIELD SCOPE-LOCK CONTRACT:
1. CANONICAL ANCHOR: Before writing new code, read ONLY the canonical example file(s)
   listed in this package's AGENTS.md or docs/codebase-map.md. Do NOT imitate patterns
   from files marked DEAD/LEGACY/DEPRECATED, even if they sit next to your target file.
2. SECURITY SELF-AUDIT: After writing your diff, run a dedicated second pass checking
   whether you copied any unsafe pattern (unchecked paths, raw SQL, missing authz,
   bounds/null assumptions, deprecated APIs) from neighboring legacy code.
3. VERTICAL SLICES ONLY: Do NOT propose horizontal stack-order plans (all migrations ->
   all services -> all UI). Deliver one runnable, testable vertical slice (<300 LOC).
4. ZERO UNSOLICITED REFACTORS: Do not reformat, rename, or "clean up" code outside the
   exact functions required for this ticket. Record adjacent tech debt in the PR body
   under "Out-of-Scope Findings" instead of editing it.
5. IMMUTABLE GUARDRAILS: Never modify linter configs, typecheck configs, CI workflows,
   existing test assertions, or ratchet baselines (except shrinking a baseline when you
   fix a ratcheted offender in the same PR).
```

---

## 3. Chesterton's Fence & Git-Archaeology Pre-Edit Protocol
```text
BEFORE removing, simplifying, or refactoring ANY existing condition, fallback,
retry, null check, timeout, feature flag, or "seemingly dead" branch in a brownfield file:
1. Run: ./scripts/chesterton-fence-check.sh --file <path> --lines <start>,<end> --symbol "<key_token>"
   (Or run git log -S "<key_token>" --oneline -n 5 and git log -L <start>,<end>:<file> -n 3.)
2. Inspect the introducing commit(s) with git show <sha> for incident IDs, PR links,
   and customer workarounds.
3. State in your research memo WHY the code was originally written (citing commit SHA).
4. IF git history is squashed/ambiguous OR references a production incident or external
   caller you cannot verify is obsolete:
   - DO NOT REMOVE IT.
   - Preserve the behavior and add:
     // CHESTERTON(<sha>): preserved legacy workaround — verify before removal
   - Flag it explicitly in your PR description for human decision.
```

---

## 4. Program Design Gate (Required Before Code in Red Zones)
Before writing implementation code in a Red-zone module, output a **<=30-line Program Design** and wait for human sign-off:
1. **File-tree diff:** Exact files to create/modify/delete.
2. **Call-stack diff:** Control-flow changes in `+`/`-` diff syntax.
3. **Types & signatures:** Exact new or modified public interfaces/schemas.
4. **Blast-radius & rollback:** Downstream consumers affected + how to revert safely.
