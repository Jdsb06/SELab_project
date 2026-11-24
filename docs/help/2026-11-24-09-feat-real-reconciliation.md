# Real reconciliation

```text
app/api/contracts.py                     |   1 -
 app/application/reconciliation.py        | 124 +++++++++++++++++++++++++
 app/main.py                              |  23 ++---
 app/providers/interfaces.py              |  14 ++-
 app/providers/sqlite/__init__.py         |   7 +-
 app/providers/sqlite/ledger.py           |  21 +++++
 openapi.yaml                             |  10 +-
 scripts/local_check.py                   |   2 +-
 tests/e2e/test_wallet_workflows.py       |  36 +++++++-
 tests/integration/test_contract.py       |   5 +-
 tests/integration/test_reconciliation.py | 151 +++++++++++++++++++++++++++++++
 tests/providers/test_transactions.py     |  17 ++++
 12 files changed, 377 insertions(+), 34 deletions(-)
```

## 1. What changed

Added a real admin reconciliation report and a full FR-1 through FR-5 end-to-end test. Removed the empty fixture marker from the API contract.

## 2. Why

An empty report can falsely imply a populated ledger passed. Independent balances and debit-credit totals must come from the same committed snapshot.

## 3. How it works

Read the account inventory, transaction headers and postings in one query-only WAL read transaction. Calculate exact per-currency and per-transaction totals in Python integer arithmetic. Compare every wallet to its postings and report discrepancies with IDs and amounts.

## 4. How it was verified

The funded-ledger test first observed an empty report. After implementation the tests passed for authorized requests, non-ASCII and missing credentials, zero-entry wallets, seed and reversal totals, corrupt postings, exact wide totals and redacted scan failures.

## 5. Risks, edge cases, and what could break

Long-running scans retain a WAL snapshot. A failed scan returns an error. Aggregate currency totals can exceed the range of an individual SQLite INTEGER.

## 6. Rollback / how to revert safely

Revert the read reporting and contract together if necessary. Reconciliation never repairs or deletes records, and the schema remains the same.

## 7. Traceability row

| Requirement | Issues | Evidence |
| --- | --- | --- |
| FR-5, TQ-3 | [#5](https://github.com/Jdsb06/SELab_project/issues/5), [#19](https://github.com/Jdsb06/SELab_project/issues/19), [#58](https://github.com/Jdsb06/SELab_project/issues/58) | [Reconciliation tests](../../tests/integration/test_reconciliation.py), [Full workflow](../../tests/e2e/test_wallet_workflows.py), [ADR 0002](../adr/0002-sqlite-wal.md) |

## 8. Suggested owner and Conventional Commit message

Jdsb06. Commit subject `feat(reconcile): verify a committed ledger snapshot`.
