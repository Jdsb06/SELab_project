# Ci verification

```text
docs/testing/ci-verification.md | 28 ++++++++++++++++++++++++++++
 1 file changed, 28 insertions(+)
```

## 1. What changed

Added a Day 1 CI verification guide. It identifies the PR Checks tab, the Actions run event, the uploaded coverage artifact, and the local commands teammates can use while checking CI.

## 2. Why

TQ-5 and NFR-6 require repeatable engineering verification. A teammate needs to know where the checks and coverage evidence are recorded. The guide documents the existing commands in one place with the same terminology as the workflow. A documentation commit on the PR branch also gives GitHub a fresh push and PR synchronization event to process.

## 3. How it works

Open the PR Checks tab and match the run to the current change. Use the Actions run metadata to distinguish a PR event from a branch push. If checks need to be reproduced, run the Make, history and image commands in the guide and keep the results with the PR evidence.

## 4. How it was verified

Run `make check`, `make build`, `actionlint`, and `python -m tools.check_help --staged` in the project environment. The existing 20 tests and coverage gate should pass. After publishing, inspect PR #50 and the Actions run list for the new commit.

## 5. Risks, edge cases, and what could break

The local commands verify the checkout. Hosted scheduling depends on GitHub Actions availability and repository settings. If no check appears, record that outcome in the PR review rather than treating the local result as a hosted run.

## 6. Rollback / how to revert safely

Revert the documentation through a reviewed PR, with its own help file. The verification guide is independent of the workflow and can be updated without changing any CI behavior.

## 7. Traceability row

| Requirement | Issue | PR | Test | Skill | Brain note |
| --- | --- | --- | --- | --- | --- |
| TQ-5, NFR-6 | [#21](https://github.com/Jdsb06/SELab_project/issues/21), [#11](https://github.com/Jdsb06/SELab_project/issues/11) | [#50](https://github.com/Jdsb06/SELab_project/pull/50) | make check, make build, actionlint | local-check (Stage 2) | PENDING-HUMAN: Record the GitHub CI trigger and local verification results in the Stage 1 evidence. |

## 8. Suggested owner and Conventional Commit message

Suggested owner A can explain how to locate a PR run and reproduce its checks. Commit message `docs(ci): record verification commands and artifacts`.
