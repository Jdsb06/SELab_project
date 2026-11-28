# Reserved authorization and atomic capture

## 1. What changed

Added payment create, inspect, confirm, capture and cancel services and HTTP adapters. Migration 0002 extends workflow state without changing migration 0001. Added the generic live-reservation port to the core debit recorder, exact workflow replay, injectable UTC expiry and migration regression evidence.

## 2. Why

EXT-2 requires funds to be reserved before capture, including against competing core debits. NFR-2 and FR-3 require checks and financial writes inside one protected unit. Checking only at capture or storing reservations in memory would violate the amendment and restart/concurrency safety. The generic provider method preserves the domain boundary under SE-6.

## 3. How it works

Create stores only workflow state. Confirm checks the payer balance less unexpired holds and records a 600-second authorization in the writer transaction. Capture changes that hold state and appends the full balanced payment through the core recorder in the same transaction; rollback restores the hold if any step fails. Transfers and reversals respect live reservations even while extension routes are disabled. Expired state is derived with the injected clock. Matching keyed retries return stored responses before validating later state.

## 4. How it was verified

Red: pytest tests/integration/test_payments.py -q failed because PaymentService was absent. The migration regression then reproduced a missing created_at default; it is retained and fixed. Green: make check passed 208 tests, Ruff and strict mypy with 96.02% coverage. Tests cover expiry, core debit/reversal reservation protection, competing authorizations, replay after reopen, ownership, full-capture limits and event-failure rollback.

## 5. Risks, edge cases, and what could break

Authorization does not move ledger value, so reconciliation reports posted balances while availability subtracts holds. Disabling routes does not release unexpired reservations. Only full capture is supported. Existing legacy rows are preserved; malformed persisted payment state is an operator integrity issue rather than permission to invent a payer or debit.

## 6. Rollback / how to revert safely

Disable payments and dependent features to hide routes. Keep migrated storage and the generic reservation check until all live holds expire. Do not rewrite migration 0001 or delete financial history. A rollback to older binaries should use a separately verified database backup because migration metadata intentionally rejects unknown newer migrations.

## 7. Traceability row

| Requirement | Issue | PR | Test | Skill | Brain note |
| --- | --- | --- | --- | --- | --- |
| EXT-2, FR-2–FR-5, NFR-2, NFR-4, SE-6, TQ-8 | #39, #20, #24 | Pending human review of this task branch | Red: pytest tests/integration/test_payments.py -q failed because PaymentService was absent. The migration regression then reproduced a missing created_at default; it is retained and fixed. Green: make check passed 208 tests, Ruff and strict mypy with 96.02% coverage. Tests cover expiry, core debit/reversal reservation protection, competing authorizations, replay after reopen, ownership, full-capture limits and event-failure rollback. | local-check | PENDING-HUMAN: Distill reserved authorization and atomic capture decisions and record the significant AI session. |

## 8. Suggested owner and Conventional Commit message

Suggested owner B. Conventional Commit: `feat(payments): reserve authorizations and capture atomically`. Ownership is proposed; the actual commit author remains the configured operator. A teammate must independently review this AI-assisted change and explain its behavior during the live walkthrough.
