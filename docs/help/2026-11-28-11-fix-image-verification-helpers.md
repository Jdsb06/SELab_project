# Image verification helpers

```text
.github/workflows/ci.yml          |  5 ++++-
 docs/api/contract.md              | 37 ++++++++++++-------------------------
 docs/demo-script.md               | 17 +++++++++++++----
 docs/reports/days-1-6-closeout.md |  2 +-
 docs/user-guide-dashboard.md      |  1 -
 5 files changed, 30 insertions(+), 32 deletions(-)
```

## 1. What changed

Mount the scripts used by the image test suite read-only, and refresh the operator walkthrough and API capability table.

## 2. Why

The hosted image built and passed startup smoke, then pytest collection failed because the merchant workflow imports scripts.local_check. The UI guide still described delivered extensions as pending.

## 3. How it works

Mount tests and their scripts into the container for validation. The production wheel and image require only runtime application files.

## 4. How it was verified

The first candidate hosted run reproduced the import failure after Docker build and smoke passed. The revised shell block and documentation links validate locally. The rerun exercises the complete job.

## 5. Risks, edge cases, and what could break

The mounts are read-only and exist only for the CI container. The container still executes under the configured non-root account.

## 6. Rollback / how to revert safely

Revert the CI mount only if the test helper is moved or the suite stops importing it.

## 7. Traceability row

TQ-3 and TQ-8 → [Day 4 CI #68](https://github.com/Jdsb06/SELab_project/pull/68) → [hosted failure](https://github.com/Jdsb06/SELab_project/actions/runs/46149844261/job/140993896060) → [hosted workflows](../../.github/workflows/ci.yml) → local-check → PENDING-HUMAN: Confirm image gate evidence.

## 8. Suggested owner and Conventional Commit message

Suggested owner C. fix(ci): include test helpers in image verification.
