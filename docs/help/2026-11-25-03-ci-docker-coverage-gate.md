# Docker coverage gate

```text
.github/workflows/ci.yml  | 10 +++++++++-
 docs/testing/test-plan.md |  9 ++++++---
 pyproject.toml            |  2 +-
 3 files changed, 16 insertions(+), 5 deletions(-)
```

## 1. What changed

`.github/workflows/ci.yml` runs the entire core e2e suite in the built image
in `docker-smoke`. `pyproject.toml` sets the branch-aware coverage minimum to
92%. The test plan records how the CI job and local quality gate apply.

## 2. Why

TQ-3 and TQ-5 call for repeatable acceptance tests on an isolated ledger.
The container health and wallet smoke covers boot and a simple SQLite write.
The e2e suite also exercises the packaged runtime through seed funding,
concurrent transfers, reversals, and reconciliation. The 92% gate gives
TQ-8 regression tests a consistent minimum in local and hosted runs.

## 3. How it works

CI builds the image and checks network startup and wallet storage, then
starts a second container with `tests/` mounted read-only at
`/srv/ledger/tests`. A temporary virtual environment inherits runtime
dependencies and adds pytest and HTTPX. Pytest loads the shared fixtures and
runs the e2e directory. The main Python job runs `make cov`, which fails
when branch-aware coverage falls below the configured 92% threshold.

## 4. How it was verified

`make check` exercises the 92% threshold and the full test suite. `actionlint`
validates the workflow. Run `docker build --pull --tag financial-ledger:ci .`
followed by `bash scripts/smoke-image.sh financial-ledger:ci` and the exact
container pytest command from `docker-smoke`. The expected result is a
successful image smoke and two passing e2e cases. Mounting outside
`/srv/ledger` originally prevented pytest from loading `tests/conftest.py`.

## 5. Risks, edge cases, and what could break

Container tests need package-index access for pytest and HTTPX. Test
files are mounted read-only and each case creates its own ledger. If branch
protection still names `docker-build`, an administrator needs to confirm
the required check name after the change to `docker-smoke`.

## 6. Rollback / how to revert safely

Reverting this commit changes test execution and configuration without any
ledger migration. When fixing a CI runner or mount issue, retain the 92%
minimum and the full e2e suite. Confirm required check names after a workflow
rollback.

## 7. Traceability row

| Requirement | Issue | PR | Test | Skill | Brain note |
| --- | --- | --- | --- | --- | --- |
| TQ-3, TQ-5, TQ-8 | [#19](https://github.com/Jdsb06/SELab_project/issues/19) | [Day 4 Docker CI PR](https://github.com/Jdsb06/SELab_project/pulls?q=is%3Apr+head%3Aci%2Fday4-docker-coverage) | [Core e2e](../../tests/e2e/test_wallet_workflows.py), [image smoke](../../scripts/smoke-image.sh) | [local-check](../../skills/local-check/SKILL.md) | PENDING-HUMAN: Record observed Docker smoke, container e2e and 92% coverage gate results. |

## 8. Suggested owner and Conventional Commit message

Suggested owner B (@jdsb06) for CI and release review.
Commit `ci(test): run core e2e in Docker and require 92% coverage`.
