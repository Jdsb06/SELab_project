# Day7 ledger matrices

```text
tests/integration/test_day7_matrices.py | 219 ++++++++++++++++++++++++++++++++
 1 file changed, 219 insertions(+)
```

## 1. What changed

test(ledger): exercise retry and reversal matrices.

## 2. Why

Exercise the Day 7 acceptance criteria for FR-2, FR-4, NFR-2, NFR-4 and EXT-2/4.

## 3. How it works

Compare the committed response and full logical snapshot around each retry or reversal. Race the requests with a bounded barrier.

## 4. How it was verified

All 36 parameter combinations passed, including conflicts, restart, failed-first keys, races and owner-only merchant correction semantics.

## 5. Risks, edge cases, and what could break

Either valid first writer may win an amount or destination race. A currency mismatch can fail before another payload claims the key.

## 6. Rollback / how to revert safely

Revert this commit together with any later changes that depend on it.

## 7. Traceability row

FR-2, FR-4, NFR-2, NFR-4 and EXT-2/4 · docs/traceability.md · docs/testing/ · local-check · PENDING-HUMAN: record independent review.

## 8. Suggested owner and Conventional Commit message

Owner B. `test(ledger): exercise retry and reversal matrices`.
