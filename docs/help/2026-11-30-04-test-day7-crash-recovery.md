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

Stop a subprocess just before its transaction commits or while delivery is leased. Compare the reopened database and retry with the original key.

## 4. How it was verified

The 37 cases passed with service subprocess SIGKILL checkpoints, outbox lease expiry, eight before and after write boundaries for each SQLite error, and an eight-writer busy storm.

## 5. Risks, edge cases, and what could break

Injected SQLite errors represent write boundaries. The delivery contract allows another attempt with the same event ID after lease expiry.

## 6. Rollback / how to revert safely

Revert this commit together with any later changes that depend on it.

## 7. Traceability row

NFR-2, NFR-4, FR-2/4 and EXT-2/6 · docs/traceability.md · docs/testing/ · local-check · PENDING-HUMAN: record independent review.

## 8. Suggested owner and Conventional Commit message

Owner D. `test(storage): verify crash recovery and write faults`.
