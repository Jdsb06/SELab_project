# Lint topic branch history

```text
scripts/ci-revision.sh        |  7 ++++---
 tests/unit/test_help_files.py | 37 +++++++++++++++++++++++++++++++++++++
 2 files changed, 41 insertions(+), 3 deletions(-)
```

## 1. What changed

The shared CI revision script selects commits that are unique to a topic branch for push validation. The help checker test suite now covers topic and main pushes.

## 2. Why

Merging main into the branch for PR #105 caused the push checks to validate two old main commits for subject and help-file policy. The pull request checks passed because their range contained only the proposed contribution.

## 3. How it works

An explicit pull request range takes priority. Topic pushes use the range from origin/main to the checked-out commit when that remote-tracking ref exists. The existing push range still applies on main, and the policy-start fallback handles runs without a usable baseline.

## 4. How it was verified

Ran `bash -n scripts/ci-revision.sh` and `.venv/bin/python -m pytest -q tests/unit/test_help_files.py`. The topic merge case failed with the old selection and passed with the fix. The main case passed both times.

## 5. Risks, edge cases, and what could break

Topic pushes can validate earlier commits unique to the same branch. Both workflow jobs fetch full history so the remote-tracking main ref is available for the comparison.

## 6. Rollback / how to revert safely

Revert the revision-script and test changes together and regenerate the help index if its contents change. No database migration is involved.

## 7. Traceability row

TQ-5 → [push CI issue #21](https://github.com/Jdsb06/SELab_project/issues/21) → `tests/unit/test_help_files.py` → CI `commitlint` and `help-file-check`. PENDING-HUMAN: Record the incorrect push range and the regression result in the team vault.

## 8. Suggested owner and Conventional Commit message

Suggested owner A (Ayush Patel). Commit with `fix(ci): validate topic commits on branch pushes`.
