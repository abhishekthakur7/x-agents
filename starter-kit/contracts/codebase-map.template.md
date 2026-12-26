# Codebase Map (`docs/codebase-map.md`)
<!-- Document ONLY what static reading, grep, or directory names get wrong. -->
<!-- Regenerate or prune quarterly; delete entries once the underlying trap is removed. -->

**Last verified:** `YYYY-MM-DD` | **Owner:** `@team-handle`

---

## 1. Entry Points & Module Ownership
| Subsystem | Path | Zone | Primary Entry Point | Package-Scoped Test Command |
| --- | --- | --- | --- | --- |
| Checkout / Money | `src/payments/` | **Red** | `src/payments/handlers/charge.ts` | `pnpm --filter payments test` |
| Invoice PDFs | `src/billing/` | **Green** | `src/billing/render_invoice.ts` | `pnpm --filter billing test` |
| Core Domain | `src/orders/` | **Yellow** | `src/orders/service.ts` | `pnpm --filter orders test` |

---

## 2. Canonical Golden Examples (Copy THESE Patterns)
Agents MUST read the matching canonical file before writing new code in that layer:
- **HTTP / RPC Handler:** `src/orders/handlers/create_order.ts` (validation, authz middleware, error mapping)
- **Repository / Data Access:** `src/payments/repo/payment_repository.ts` (parameterized queries, explicit transactions)
- **Background Worker / Queue Consumer:** `src/jobs/consumers/send_receipt.ts` (idempotency key + dead-letter handling)
- **Integration Test:** `src/orders/__tests__/create_order.integration.test.ts` (hermetic DB fixture, no shared state)

---

## 3. Misnomer Directories & Naming Traps
- **`src/billing/` is NOT money movement.** It only renders PDF invoices. All card charges, refunds, and ledger writes live in `src/payments/`.
- **`src/v1/` is still live for mobile clients <3.4.** Do not assume `v1` means dead; check `src/v1/routes.ts` telemetry tags before removing endpoints.

---

## 4. Deprecated / Graveyard Zones (DO NOT READ OR COPY)
> Patterns in these paths are from earlier architectural eras and may contain known security or reliability flaws. Ratcheted in `.ci/ratchet-baseline.json`.

| Path | Status | Replacement | Notes |
| --- | --- | --- | --- |
| `src/payments/legacy_repo.py` | **DEAD / FROZEN** | `src/payments/repo/payment_repository.py` | Raw SQL string interpolation; banned for new imports |
| `src/shared/old_http_client.ts` | **DEPRECATED** | `src/shared/http_client.ts` | Missing retry jitter & circuit breaker |
| `tests/enzyme/**` | **MIGRATING** | `tests/rtl/**` | Use React Testing Library for all new tests |

---

## 5. Invisible Indirection & Hidden Runtime Coupling
- **Dependency Injection wiring:** `src/container/bindings.ts` binds interfaces by string token; grep for the interface name alone misses concrete implementations.
- **String-dispatched async queues:** Jobs are enqueued via `queue.publish("order.settled.v2", ...)` and consumed in `src/workers/registry.ts`.
- **Database triggers & views:** `migrations/202104_ledger_balance_trigger.sql` updates `account_balances` on `INSERT INTO ledger_entries`—application code does not update `account_balances` directly.
- **External downstream consumers:** The `analytics_events` Kafka topic and `public.orders_export_v1` SQL view are read by the Data Warehouse team (schema changes require Expand-Contract across 3 PRs).
