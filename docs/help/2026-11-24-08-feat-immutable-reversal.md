# Immutable reversal

```text
app/api/contracts.py                |  15 ++--
 app/application/ledger.py           | 162 ++++++++++++++++++++++++++----------
 app/domain/ledger.py                |   3 +-
 app/main.py                         |   1 +
 app/providers/interfaces.py         |   7 ++
 app/providers/sqlite/ledger.py      |  44 +++++++++-
 openapi.yaml                        |   1 +
 tests/integration/test_reversals.py | 130 +++++++++++++++++++++++++++++
 8 files changed, 310 insertions(+), 53 deletions(-)
```

## 1. What changed

Served transaction lookup and a keyed reversal route through the ledger service. Added compensated posting, exact replay and the derived reversed-by reference.

## 2. Why

FR-4 requires committed entries to stay immutable. Concurrent corrections can otherwise compensate the same transaction twice or spend funds that another request has already used.

## 3. How it works

Acquire the existing SQLite write unit, claim the reversal key scoped to the original transaction, and load the committed postings. Swap debit and credit directions and check resulting balances. Append the correction, event and saved response in the same commit. The existing unique reversal reference adds a database-level guard.

## 4. How it was verified

The new lookup regression first returned the Stage 2 status 501. Reversal, rollback, in-flight transfer and OpenAPI regression tests then passed. Concurrent reversals produced one financial effect, and a partly spent seed was rejected until replenished.

## 5. Risks, edge cases, and what could break

A replay must return the stored body even after a subsequent reversal is discoverable by lookup. A stale in-flight claim and a changed request reason still use the existing conflict path.

## 6. Rollback / how to revert safely

If the API is rolled back, keep the committed original and reversal rows. This change uses the existing schema. Correct data with reviewed append-only transactions.

## 7. Traceability row

| Requirement | Issues | Evidence |
| --- | --- | --- |
| FR-4, TQ-2, TQ-4 | [#4](https://github.com/Jdsb06/SELab_project/issues/4), [#18](https://github.com/Jdsb06/SELab_project/issues/18), [#58](https://github.com/Jdsb06/SELab_project/issues/58) | [ADR 0006](../adr/0006-reversals.md), [Reversal tests](../../tests/integration/test_reversals.py) |

## 8. Suggested owner and Conventional Commit message

Jdsb06. Commit subject `feat(ledger): retrieve and reverse committed transactions`.
