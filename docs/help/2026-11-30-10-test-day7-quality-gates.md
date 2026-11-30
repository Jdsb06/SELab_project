# Day7 quality gates

```text
.github/workflows/ci.yml                         |  4 +-
 .github/workflows/hardening.yml                  | 34 +++++++++++
 .gitignore                                       |  2 +
 Makefile                                         |  3 +-
 pyproject.toml                                   |  8 ++-
 tests/integration/test_day7_payout_boundaries.py | 32 ++++++++++
 tests/integration/test_day7_performance.py       | 74 ++++++++++++++++++++++++
 tests/unit/test_capture_fees.py                  | 10 ++++
 tests/unit/test_check_traceability.py            | 51 +++++++++++++++-
 tests/unit/test_day7_quality.py                  | 38 ++++++++++++
 tests/unit/test_day7_worker.py                   | 54 +++++++++++++++++
 tests/unit/test_ledger_rules.py                  | 33 ++++++-----
 tests/unit/test_local_check.py                   | 44 ++++++++++++++
 tests/unit/test_webhook_transport.py             | 55 +++++++++++++++++-
 tools/check_quality.py                           | 55 ++++++++++++++++++
 15 files changed, 477 insertions(+), 20 deletions(-)
```

## 1. What changed

test(quality): enforce branch mutation and latency budgets.

## 2. Why

Exercise the Day 7 acceptance criteria for NFR-1, NFR-2 and TQ-1/4/6.

## 3. How it works

The file list above identifies the affected entry points. The 387-test backend suite reached 92.37 percent overall and 100 percent domain branch coverage. Mutation triage killed 106 of 107 and all four local endpoint budgets passed.

## 4. How it was verified

The 387-test backend suite reached 92.37 percent overall and 100 percent domain branch coverage. Mutation triage killed 106 of 107 and all four local endpoint budgets passed.

## 5. Risks, edge cases, and what could break

Use a disposable SQLite file for ledger verification. See the Day 7 test report for environment limits.

## 6. Rollback / how to revert safely

Revert this commit together with any later changes that depend on it.

## 7. Traceability row

NFR-1, NFR-2 and TQ-1/4/6 · docs/traceability.md · docs/testing/ · local-check · PENDING-HUMAN: record independent review.

## 8. Suggested owner and Conventional Commit message

Owner B. `test(quality): enforce branch mutation and latency budgets`.
