# Day three verification

```text
README.md                                      | 49 ++++++++++++++++--
 docs/api/contract.md                           | 31 ++++++------
 docs/design/architecture.md                    |  2 +-
 docs/reports/day-3-r10.md                      | 69 ++++++++++++++++++++++++++
 docs/testing/day-3-traceability.md             | 14 ++++++
 docs/testing/results/concurrency-2026-11-24.md | 16 ++++++
 6 files changed, 159 insertions(+), 22 deletions(-)
```

## 1. What changed

Documented the Day 3 curl quickstart, seed command, traceability matrix, eight measured WAL workloads, and R10 handoff.

## 2. Why

NFR-1 calls for measured concurrency evidence. The merge handoff needs the real accounting results and the remaining human checks.

## 3. How it works

The benchmark creates fresh WAL databases, starts eight independent workers through a barrier, and compares outcomes, posted totals and final balances. The quickstart demonstrates the same ledger via HTTP and the local seed CLI.

## 4. How it was verified

Generated the report with `python -m scripts.run_concurrency`. All eight scenarios passed. The real curl transfer replay returned an identical response and left balances at 750 and 250 minor units. Documentation links resolve.

## 5. Risks, edge cases, and what could break

Measured timings depend on the test host. The correctness criteria are the result counts, balances, balanced postings and one effect per key. The Stage 2 reconciliation smoke fixture does not scan the database.

## 6. Rollback / how to revert safely

Revert the documentation commit if necessary. The generated report and quickstart do not change persisted ledger history.

## 7. Traceability row

| Requirements | Issues | Verification | Evidence |
| --- | --- | --- | --- |
| FR-1 through FR-3, NFR-1, SE-5 | [#1](https://github.com/Jdsb06/SELab_project/issues/1), [#2](https://github.com/Jdsb06/SELab_project/issues/2), [#3](https://github.com/Jdsb06/SELab_project/issues/3), [#6](https://github.com/Jdsb06/SELab_project/issues/6) | Curl, coverage, bounded parallel workloads | [Traceability](../testing/day-3-traceability.md), [concurrency report](../testing/results/concurrency-2026-11-24.md), [R10](../reports/day-3-r10.md) |

## 8. Suggested owner and Conventional Commit message

Day 3 lead Jdsb06. Commit subject `docs(day3): record core verification and handoff`.
