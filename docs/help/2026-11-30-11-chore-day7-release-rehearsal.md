# Day7 release rehearsal

```text
.github/workflows/hardening.yml | 20 ++++++++++++++++++++
 CHANGELOG.md                    | 15 +++++++++++++++
 scripts/rehearse-release.sh     | 27 +++++++++++++++++++++++++++
 scripts/simulate_transfer.py    |  1 +
 4 files changed, 63 insertions(+)
```

## 1. What changed

chore(release): rehearse v1.0.0 from a clean clone.

## 2. Why

Exercise the Day 7 acceptance criteria for NFR-6, SK-1/2 and SE-7.

## 3. How it works

The file list above identifies the affected entry points. Shell syntax, actionlint and release version consistency passed. The clean-clone script runs the complete check target, both simulations, dashboard local-check and the release dry run.

## 4. How it was verified

Shell syntax, actionlint and release version consistency passed. The clean-clone script runs the complete check target, both simulations, dashboard local-check and the release dry run.

## 5. Risks, edge cases, and what could break

Use a disposable SQLite file for ledger verification. See the Day 7 test report for environment limits.

## 6. Rollback / how to revert safely

Revert this commit together with any later changes that depend on it.

## 7. Traceability row

NFR-6, SK-1/2 and SE-7 · docs/traceability.md · docs/testing/ · local-check · PENDING-HUMAN: record independent review.

## 8. Suggested owner and Conventional Commit message

Owner D. `chore(release): rehearse v1.0.0 from a clean clone`.
