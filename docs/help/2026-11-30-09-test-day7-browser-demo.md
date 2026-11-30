# Day7 browser demo

```text
.github/workflows/frontend.yml | 26 +++++++++++++++++++++++++-
 frontend/playwright.config.ts  | 28 +++++++++++++++++++---------
 scripts/demo-headless.sh       | 19 +++++++++++++++++++
 tests/e2e/compose.day7.yml     | 26 ++++++++++++++++++++++++++
 tests/e2e/dashboard_server.py  |  7 ++++++-
 5 files changed, 95 insertions(+), 11 deletions(-)
```

## 1. What changed

test(e2e): cover three browsers and rehearse the compose demo.

## 2. Why

Exercise the Day 7 acceptance criteria for EXT-9, TQ-3 and NFR-6.

## 3. How it works

The file list above identifies the affected entry points. Playwright discovers all three engines, type checking and actionlint passed, and the container rehearsal is wired to a clean CI checkout. See the evidence report for observed local runs.

## 4. How it was verified

Playwright discovers all three engines, type checking and actionlint passed, and the container rehearsal is wired to a clean CI checkout. See the evidence report for observed local runs.

## 5. Risks, edge cases, and what could break

Use a disposable SQLite file for ledger verification. See the Day 7 test report for environment limits.

## 6. Rollback / how to revert safely

Revert this commit together with any later changes that depend on it.

## 7. Traceability row

EXT-9, TQ-3 and NFR-6 · docs/traceability.md · docs/testing/ · local-check · PENDING-HUMAN: record independent review.

## 8. Suggested owner and Conventional Commit message

Owner A. `test(e2e): cover three browsers and rehearse the compose demo`.
