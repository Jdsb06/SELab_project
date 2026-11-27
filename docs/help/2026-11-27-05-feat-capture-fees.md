# Atomic integer capture fees

## 1. What changed

Added checked basis-point arithmetic in the domain, validated optional fee configuration, and a three-party capture posting when the fee is nonzero. Capture records fee metadata and creates a zero-opening platform account in the same protected unit. Removed the older standalone admin fee route and refreshed OpenAPI.

## 2. Why

EXT-3 requires the fee and payment to commit together using exact integer minor units. Floating multiplication, separate fee transactions and independent admin debits were rejected because they can round incorrectly or separate the fee from settlement. Quotient and remainder multiplication keeps every intermediate within the signed-64-bit money range.

## 3. How it works

With fees enabled, startup validates the configured 0..10000 basis points. Capture computes floor(amount*bps/10000), debits the payer for the gross amount, credits the merchant for the nonzero net and the platform for the nonzero fee. The core recorder checks currencies, balances and overflow, appends entries and events, and commits the intent and exact keyed response atomically. Zero-value entries are omitted.

## 4. How it was verified

Red: pytest tests/unit/test_capture_fees.py -q failed because the fee module did not exist. Green: make check passed 230 tests with 96.03% coverage, Ruff and strict mypy. Hypothesis compares exact results throughout the int64 amount range; explicit tests cover floor rounding, zero and 100% fees, invalid configuration, balanced posting and rollback of a newly created fee account.

## 5. Risks, edge cases, and what could break

Fees are retained by the platform on refunds; the merchant must fund a gross refund. Disabling fees affects only later captures; old capture metadata remains unchanged and replay returns the old result. A full-rate fee legitimately gives the merchant no credit entry. Platform account balance overflow fails the whole capture.

## 6. Rollback / how to revert safely

Disable the fees module while keeping merchants and payments enabled to make future fees zero. Keep committed fee accounts and postings for reconciliation. Revert this code commit only after preserving the database and checking dependent refund code; never erase historical fee entries or edit applied migrations.

## 7. Traceability row

| Requirement | Issue | PR | Test | Skill | Brain note |
| --- | --- | --- | --- | --- | --- |
| EXT-3, NFR-2, TQ-6, SE-6 | #40 | Pending human review of this task branch | Red: pytest tests/unit/test_capture_fees.py -q failed because the fee module did not exist. Green: make check passed 230 tests with 96.03% coverage, Ruff and strict mypy. Hypothesis compares exact results throughout the int64 amount range; explicit tests cover floor rounding, zero and 100% fees, invalid configuration, balanced posting and rollback of a newly created fee account. | local-check | PENDING-HUMAN: Distill atomic integer capture fees decisions and record the significant AI session. |

## 8. Suggested owner and Conventional Commit message

Suggested owner C. Conventional Commit: `feat(payments): post checked platform fees with capture`. Ownership is proposed; the actual commit author remains the configured operator. A teammate must independently review this AI-assisted change and explain its behavior during the live walkthrough.
