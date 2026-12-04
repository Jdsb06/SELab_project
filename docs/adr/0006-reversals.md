# 0006. Single full reversal and partly-spent seed rejection

- Status: Accepted technical design; human evidence pending
- Date: 2026-11-23
- Decision makers: A/B/C/D at Stage 2 review
- Requirements: Financial_Ledger_SRS_2.pdf v1.1; see context and linked design

## Context and problem statement

FR-4 allows one compensation for transfer or fixture opening without negative wallet balances. Editing the original would destroy audit evidence.

## Decision drivers

Financial correctness, auditable history, deterministic testing and Stage 2 scope.

## Considered options

Edit/delete originals; partial reversals; full linked compensating transaction once.

## Decision outcome

Only TRANSFER and SEED originals can be reversed. Read original entries under the writer lock, check not already reversed, swap each direction preserving amounts and currency, check current funds on every debited non-system account, and append REVERSAL plus UNIQUE reversal_of. Do not reverse reversals, captures, refunds, fees or payouts through the core endpoint; extensions own their corrections. Reversing a partly-spent seed fails when current balance cannot cover the original seed; no partial compensation.

## Consequences

History remains complete and concurrent reversals cannot double-compensate. A rejected reversal leaves original, balances, entries, key state and outbox unchanged. Replenishment can make a later full reversal eligible. The unique seed index still prevents reseeding after reversal. TBD-2 seed/reversal semantics closed.

## Validation

See [architecture](../design/architecture.md), [data model](../design/data-model.md)
and [test plan](../testing/test-plan.md). Stage 2 validates schema/infrastructure;
Day 3 must prove the described financial behavior before marking its issues done.

## Brain evidence

[[resources/wallet-seed-funding]] ([wallet and seed evidence](../../brain/resources/wallet-seed-funding.md#project-evidence-and-limits)) documents the original seed posting and links the wallet lifecycle tests that exercise seed reversals.

[Kanav's reversal note](../../brain/resources/immutable-reversal-behavior.md)
covers the compensating entries, exact retries and the once-only rule. Source
review is pending. The [reversal regressions](../../tests/integration/test_reversals.py)
provide the current-funds and underfunded-seed examples.

PENDING-HUMAN: Review the reversal note and add distilled evidence for
eligibility and the current-funds check.
