# Day7 process stress

```text
.github/workflows/hardening.yml           |  20 +++
 docs/testing/results/stress-2026-11-30.md |  33 +++++
 scripts/run_stress.py                     | 219 ++++++++++++++++++++++++++++++
 scripts/soak-tests.sh                     |  17 +++
 tests/integration/test_day7_stress.py     |  25 ++++
 5 files changed, 314 insertions(+)
```

## 1. What changed

test(concurrency): measure mixed process stress and soak.

## 2. Why

Exercise the Day 7 acceptance criteria for FR-3, NFR-1 and TQ-4.

## 3. How it works

Spawn independent processes against one WAL database. Interleave shared and unique keys, reversals and payment writes, then validate the resulting ledger and SQLite file.

## 4. How it was verified

The 20-run stress command recorded 23,040 calls and no timeouts. Reconciliation, expected balances and SQLite integrity passed each run.

## 5. Risks, edge cases, and what could break

The reported timings describe this machine and workload. Any worker timeout or incorrect effect makes the run fail.

## 6. Rollback / how to revert safely

Revert this commit together with any later changes that depend on it.

## 7. Traceability row

FR-3, NFR-1 and TQ-4 · docs/traceability.md · docs/testing/ · local-check · PENDING-HUMAN: record independent review.

## 8. Suggested owner and Conventional Commit message

Owner A. `test(concurrency): measure mixed process stress and soak`.
