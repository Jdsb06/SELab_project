# Rehearse after release

```text
docs/testing/ci-verification.md      |  5 +++
 scripts/rehearse-release.sh          | 14 +++++--
 tests/unit/test_release_rehearsal.py | 79 ++++++++++++++++++++++++++++++++++++
 3 files changed, 95 insertions(+), 3 deletions(-)
```

## 1. What changed

The clean-clone rehearsal derives the tag from the project version and recognizes a version already published from an ancestor.

## 2. Why

The Stage 1 PR ran the complete test suite then failed because it tried the v1.0.0 dry run from a later commit. A follow-up PR should still pass its rehearsal after a release.

## 3. How it works

The rehearsal continues to run history checks, build, tests and skills. It prints the published commit when the version is already tagged. For an untagged version or the tagged commit it runs the dry run.

## 4. How it was verified

The regression first reproduced the tag mismatch, then passed with the fix. Bash syntax, Ruff, mypy and documentation checks passed.

## 5. Risks, edge cases, and what could break

An existing tag on unrelated history still fails. The actual release script keeps its original version and commit checks.

## 6. Rollback / how to revert safely

Revert the rehearsal change through a reviewed PR if the release workflow changes. The published tag and container are outside this patch.

## 7. Traceability row

See [the failed rehearsal](https://github.com/Jdsb06/SELab_project/actions/runs/47405780478/job/145295821791), [the regression](../../tests/unit/test_release_rehearsal.py) and [CI verification](../testing/ci-verification.md).

## 8. Suggested owner and Conventional Commit message

Suggested reviewer: Ayush Patel. Commit: `fix(ci): rehearse later commits after a release`.
