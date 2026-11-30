# Day7 health lifespan

```text
tests/integration/test_health.py | 28 ++++++++--------------------
 1 file changed, 8 insertions(+), 20 deletions(-)
```

## 1. What changed

fix(tests): start the app for isolated health checks.

## 2. Why

Exercise the Day 7 acceptance criteria for NFR-5/6, TQ-5 and TQ-8.

## 3. How it works

The file list above identifies the affected entry points. Both health tests failed when run first at seed 7009. The original status and body assertions now pass in separate xdist workers with the disposable lifespan fixture.

## 4. How it was verified

Both health tests failed when run first at seed 7009. The original status and body assertions now pass in separate xdist workers with the disposable lifespan fixture.

## 5. Risks, edge cases, and what could break

Use a disposable SQLite file for ledger verification. See the Day 7 test report for environment limits.

## 6. Rollback / how to revert safely

Revert this commit together with any later changes that depend on it.

## 7. Traceability row

NFR-5/6, TQ-5 and TQ-8 · docs/traceability.md · docs/testing/ · local-check · PENDING-HUMAN: record independent review.

## 8. Suggested owner and Conventional Commit message

Owner A. `fix(tests): start the app for isolated health checks`.
