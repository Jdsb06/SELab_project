# Day7 crash recovery

```text
tests/integration/day7_recovery_child.py |  79 ++++++++++
 tests/integration/test_day7_recovery.py  | 263 +++++++++++++++++++++++++++++++
 2 files changed, 342 insertions(+)
```

## 1. What changed

test(storage): verify crash recovery and write faults.

## 2. Why

Exercise the Day 7 acceptance criteria for NFR-2, NFR-4, FR-2/4 and EXT-2/6.

## 3. How it works

The file list above identifies the affected entry points. The 37 cases passed with service subprocess SIGKILL checkpoints, outbox lease expiry, eight before and after write boundaries for each SQLite error, and an eight-writer busy storm.

## 4. How it was verified

The 37 cases passed with service subprocess SIGKILL checkpoints, outbox lease expiry, eight before and after write boundaries for each SQLite error, and an eight-writer busy storm.

## 5. Risks, edge cases, and what could break

Use a disposable SQLite file for ledger verification. See the Day 7 test report for environment limits.

## 6. Rollback / how to revert safely

Revert this commit together with any later changes that depend on it.

## 7. Traceability row

NFR-2, NFR-4, FR-2/4 and EXT-2/6 · docs/traceability.md · docs/testing/ · local-check · PENDING-HUMAN: record independent review.

## 8. Suggested owner and Conventional Commit message

Owner D. `test(storage): verify crash recovery and write faults`.
