# Release tag history

```text
.github/workflows/ci.yml        | 12 ++++++++++--
 CONTRIBUTING.md                 | 10 ++++++----
 docs/testing/ci-verification.md | 24 +++++++++++++++++++++++-
 scripts/rehearse-release.sh     |  4 ++++
 tests/unit/test_help_files.py   | 21 ++++++++++++++++++++-
 tools/check_help.py             | 13 +++++++++++++
 tools/commit_history.py         | 16 ++++++++++++++++
 tools/commitlint.py             | 26 ++++++++++++++++++--------
 8 files changed, 110 insertions(+), 16 deletions(-)
```

## 1. What changed

The reusable CI jobs opt into the tag history rules on tag refs. The release rehearsal checks the same history before running the full suite.

## 2. Why

The release audit rejected two already-merged web edits even though the candidate's normal CI and help index passed. The fixes and their review trail remain visible in PR #106.

## 3. How it works

The release jobs inspect full commit IDs and log the two recorded exceptions. Every other commit still needs a conventional subject and one completed help file. The tag job also checks the current help index.

## 4. How it was verified

The new unit test passed with both history validators. It proves the recorded commit still fails ordinary mode and that a later invalid commit still fails tag mode. Ruff, mypy and the tag-mode checks passed on the audited history.

## 5. Risks, edge cases, and what could break

History exceptions are limited to two complete Git object IDs. A similar title, later edit or newly created commit receives the ordinary check.

## 6. Rollback / how to revert safely

Revert this change through a reviewed PR if the release policy is replaced. The tag history will again report both web edits until the replacement addresses them.

## 7. Traceability row

R2, R3, TQ-8 and Stage 4. See [CI verification](../testing/ci-verification.md), [the regression](../../tests/unit/test_help_files.py) and [PR #106](https://github.com/Jdsb06/SELab_project/pull/106).

## 8. Suggested owner and Conventional Commit message

Suggested reviewer: Ayush Patel. Commit: `fix(ci): validate release tags with recorded history exceptions`.
