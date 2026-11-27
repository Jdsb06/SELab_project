# Linked partial and full refunds

## 1. What changed

Implemented merchant-owned partial and full refunds, linked immutable refund transaction storage, refund-link inspection routes, cumulative state and feature activation. Migration 0003 adds append-only refund links; existing capture and ledger records remain retrievable. Updated provider ports, adapters and OpenAPI.

## 2. Why

EXT-4 requires cumulative refunds to stay within the capture and to append new linked history. NFR-2 and TQ-4 require race safety and complete rollback. Updating the original capture or checking refund totals outside the writer transaction would lose audit evidence or allow excess concurrent refunds.

## 3. How it works

The service scopes the key to merchant, intent and refund operation, checks exact replay first, then reads owned capture state and remaining refundable amount. It debits the merchant and credits the original payer through the core recorder, updates cumulative workflow state, appends an immutable link and stores the response before commit. Fees stay on the platform; insufficient gross funding rejects the entire attempt.

## 4. How it was verified

Red: pytest tests/integration/test_payments.py::test_partial_full_refunds_and_replay -q reached capture then failed with missing refund method. Green: make check passed 234 tests, Ruff and strict mypy with 96.06% coverage. New tests prove partial/full transitions, persistent exact replay, changed-payload rejection, competing refunds, ownership, retained fees, insufficient merchant funds and rollback after an injected link-write failure.

## 5. Risks, edge cases, and what could break

A fee-bearing capture may leave the merchant unable to refund the gross amount until it has other available funds. This is an explicit retained-fee policy, not a partial automatic refund. Disabling refunds hides its routes without removing previously linked transactions. Refund link tables reject update, delete and replace.

## 6. Rollback / how to revert safely

Disable refunds at startup to stop new refunds while preserving capture and reconciliation. Keep migration 0003 and refund history; older binaries intentionally reject unknown migration versions. Restore only from a separately verified backup if an older runtime must be used. Never delete posted refunds to reverse an operational error.

## 7. Traceability row

| Requirement | Issue | PR | Test | Skill | Brain note |
| --- | --- | --- | --- | --- | --- |
| EXT-4, FR-4, NFR-2, NFR-4, TQ-4, SE-6 | #41 | Pending human review of this task branch | Red: pytest tests/integration/test_payments.py::test_partial_full_refunds_and_replay -q reached capture then failed with missing refund method. Green: make check passed 234 tests, Ruff and strict mypy with 96.06% coverage. New tests prove partial/full transitions, persistent exact replay, changed-payload rejection, competing refunds, ownership, retained fees, insufficient merchant funds and rollback after an injected link-write failure. | local-check | PENDING-HUMAN: Distill linked partial and full refunds decisions and record the significant AI session. |

## 8. Suggested owner and Conventional Commit message

Suggested owner D. Conventional Commit: `feat(payments): append bounded idempotent refunds`. Ownership is proposed; the actual commit author remains the configured operator. A teammate must independently review this AI-assisted change and explain its behavior during the live walkthrough.
