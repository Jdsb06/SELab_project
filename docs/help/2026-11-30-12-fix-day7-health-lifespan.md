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

Use the existing fixture that starts and stops FastAPI with a new database for each test. Keep the original positive and read-only method assertions.

## 4. How it was verified

Both health tests failed when run first at seed 7009. The original status and body assertions now pass in separate xdist workers with the disposable lifespan fixture.

## 5. Risks, edge cases, and what could break

This fixes the test startup lifecycle. Running the health tests alone should continue to exercise the same HTTP contract.

## 6. Rollback / how to revert safely

Revert this commit together with any later changes that depend on it.

## 7. Traceability row

NFR-5/6, TQ-5 and TQ-8 · docs/traceability.md · docs/testing/ · local-check · PENDING-HUMAN: record independent review.

## 8. Suggested owner and Conventional Commit message

Owner A. `fix(tests): start the app for isolated health checks`.
