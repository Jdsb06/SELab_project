# Day7 stateful ledger

```text
.github/workflows/hardening.yml         |  28 +++++
 pyproject.toml                          |   1 +
 tests/integration/test_day7_stateful.py | 205 ++++++++++++++++++++++++++++++++
 3 files changed, 234 insertions(+)
```

## 1. What changed

test(ledger): run stateful accounting invariants.

## 2. Why

Exercise the Day 7 acceptance criteria for FR-1/2/3/4/5, NFR-1/2, EXT-2/3/4/5.

## 3. How it works

The file list above identifies the affected entry points. The fixed-seed nightly-equivalent run passed 1,000 sequences at up to 24 steps each. The CI workflow uses 100 examples for pull requests.

## 4. How it was verified

The fixed-seed nightly-equivalent run passed 1,000 sequences at up to 24 steps each. The CI workflow uses 100 examples for pull requests.

## 5. Risks, edge cases, and what could break

Use a disposable SQLite file for ledger verification. See the Day 7 test report for environment limits.

## 6. Rollback / how to revert safely

Revert this commit together with any later changes that depend on it.

## 7. Traceability row

FR-1/2/3/4/5, NFR-1/2, EXT-2/3/4/5 · docs/traceability.md · docs/testing/ · local-check · PENDING-HUMAN: record independent review.

## 8. Suggested owner and Conventional Commit message

Owner C. `test(ledger): run stateful accounting invariants`.
