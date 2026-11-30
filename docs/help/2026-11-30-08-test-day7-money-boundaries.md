# Day7 money boundaries

```text
frontend/src/money.test.ts           | 18 ++++++++
 tests/integration/test_day7_money.py | 86 ++++++++++++++++++++++++++++++++++++
 tests/unit/test_capture_fees.py      | 10 +++++
 3 files changed, 114 insertions(+)
```

## 1. What changed

test(money): cover exact amounts across backend and dashboard.

## 2. Why

Exercise the Day 7 acceptance criteria for NFR-2, TQ-6 and EXT-3/9.

## 3. How it works

The file list above identifies the affected entry points. Thirty backend cases passed, including raw JSON tokens and 120,000 fee input pairs. Frontend unit tests exercise signed int64 display and safe-number submission.

## 4. How it was verified

Thirty backend cases passed, including raw JSON tokens and 120,000 fee input pairs. Frontend unit tests exercise signed int64 display and safe-number submission.

## 5. Risks, edge cases, and what could break

Use a disposable SQLite file for ledger verification. See the Day 7 test report for environment limits.

## 6. Rollback / how to revert safely

Revert this commit together with any later changes that depend on it.

## 7. Traceability row

NFR-2, TQ-6 and EXT-3/9 · docs/traceability.md · docs/testing/ · local-check · PENDING-HUMAN: record independent review.

## 8. Suggested owner and Conventional Commit message

Owner D. `test(money): cover exact amounts across backend and dashboard`.
