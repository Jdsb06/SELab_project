# 0005. Immutability via SQLite triggers

- Status: Accepted technical design; human evidence pending
- Date: 2026-11-23
- Decision makers: A/B/C/D at Stage 2 review
- Requirements: Financial_Ledger_SRS_2.pdf v1.1; see context and linked design

## Context and problem statement

FR-4 requires committed transactions and entries to reject UPDATE/DELETE, including direct SQL operations.

## Decision drivers

Financial correctness, auditable history, deterministic testing and Stage 2 scope.

## Considered options

Application-only guards; BEFORE triggers with RAISE(ABORT); write-once external storage.

## Decision outcome

Install four BEFORE UPDATE/DELETE triggers on transactions and entries with RAISE(ABORT). Also block identity/unique-key INSERT/REPLACE using BEFORE INSERT guards so recursive-trigger defaults cannot permit replacement. Do not add mutable ledger status; derive reversal state from links. On any SQL error the unit of work rolls back. Correction appends compensation. Database schema owners remain privileged and must not drop enforcement during normal operation.

## Consequences

History is protected beyond the API. ABORT affects a statement, so adapter rollback is still required. Other tables, including cached account balances, are mutable and need service invariants/reconciliation. Trigger tests use direct SQL. TBD-2 immutability closed.

## Validation

See [architecture](../design/architecture.md), [data model](../design/data-model.md)
and [test plan](../testing/test-plan.md). Stage 2 validates schema/infrastructure;
Day 3 must prove the described financial behavior before marking its issues done.

## Brain evidence

[[resources/wallet-seed-funding]] ([seed posting and rollback](../../brain/resources/wallet-seed-funding.md#project-evidence-and-limits)) covers the atomic seed write and rollback.

[Kanav's reversal note](../../brain/resources/immutable-reversal-behavior.md)
covers the linked compensation and original-entry preservation. Source review
is pending. The [provider regressions](../../tests/providers/test_day7_integrity.py)
cover the runtime schema boundary and immutable history.

PENDING-HUMAN: Distill the append-only triggers, replacement guards and
schema-owner boundary.

[[resources/reconciliation]] ([drift without repair](../../brain/resources/reconciliation.md#how-drift-is-reported)) supports the consequence that mutable cached balances need independent checking. It does not replace the pending trigger and replacement-guard research assigned to Kanav.
