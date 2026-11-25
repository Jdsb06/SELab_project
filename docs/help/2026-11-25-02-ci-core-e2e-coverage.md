# Core e2e coverage

```text
.github/workflows/ci.yml           | 10 ++++-
 docs/testing/test-plan.md          |  9 +++--
 pyproject.toml                     |  2 +-
 tests/e2e/test_wallet_workflows.py | 79 +++++++++++++++++++++++++++++++++-----
 tests/integration/test_contract.py | 31 +++++++++++++++
 5 files changed, 117 insertions(+), 14 deletions(-)
```

## 1. What changed

The core e2e suite now exercises competing HTTP debits and partly-spent seed
reversal rejection. The OpenAPI tests assert the audit links, reversal header,
and admin credential and error contracts. The CI `docker-smoke` job starts the
built image and runs the whole e2e directory in another container. `pyproject.toml`
enforces at least 92% branch-aware coverage for `make cov` and `make check`.

## 2. Why

TQ-3 requires all release features to be exercised through their entry points.
The earlier sequential test passed without demonstrating HTTP concurrency for
FR-3. TQ-4 calls for rejecting a partly-spent seed reversal. Health and a wallet
round trip alone exercise only a small part of the image. Running the full suite
in the image covers runtime Python, packaged ledger code, and SQLite as the
non-root image user. The project-wide coverage gate retains TQ-8 regressions.

## 3. How it works

One test starts a fresh ledger, seeds 1000 minor units, makes and replays a
transfer across app restart, and observes the spent-seed reversal rejection.
It then reverses the transfer, verifies balances and reads reconciliation.
The other starts two HTTP transfers together against 100 minor units and
expects one 201, one 409, and final balances of 20 and 80. CI first exercises
real network health and wallet storage, then mounts `tests/` read-only in a
fresh container and runs pytest from the image's project directory. The
temporary test virtualenv inherits the runtime packages, adds pytest and
HTTPX, and is discarded with the container.

## 4. How it was verified

`make check` passed 188 tests at 95.60% coverage with the 92% gate enabled.
`make build`, `actionlint`, and `.venv/bin/python -m pytest -q tests/e2e
tests/integration/test_contract.py` passed. `docker build --pull --tag
financial-ledger:ci .` and `bash scripts/smoke-image.sh financial-ledger:ci`
passed. The initial Docker pytest run outside the project root failed to
load `tests/conftest.py`. Running the `docker-smoke` step with the mount at
`/srv/ledger/tests` loaded the fixture and passed both e2e cases.

## 5. Risks, edge cases, and what could break

The container test uses network access to install its test dependencies. The
host HTTP smoke can pass independently of those dependencies. The race uses a
bounded start barrier and the ledger's bounded SQLite writer wait. If branch
protection names the former `docker-build` check, a repository administrator
must update the required check to `docker-smoke` after verifying the new run.

## 6. Rollback / how to revert safely

The change affects test execution and repository configuration. A revert has
no database impact. If runners cannot execute the image suite, fix the runner
or the mount and retain `tests/e2e/` and the 92% minimum while restoring the CI
gate. Confirm required check names against the workflow after a config rollback.

## 7. Traceability row

| Requirement | Issue | PR | Test | Skill | Brain note |
| --- | --- | --- | --- | --- | --- |
| FR-1–FR-5, TQ-3, TQ-4, TQ-5 | [#19](https://github.com/Jdsb06/SELab_project/issues/19), [#20](https://github.com/Jdsb06/SELab_project/issues/20) | Pending Day 4 core PR | [E2e workflows](../../tests/e2e/test_wallet_workflows.py), [API contract](../../tests/integration/test_contract.py) | [simulate-transfer](../../skills/simulate-transfer/SKILL.md) | PENDING-HUMAN: Record observed core e2e, Docker and 92% CI gate results. |

## 8. Suggested owner and Conventional Commit message

Suggested owner B (@jdsb06), with a CI and release review.
Commit `ci(test): gate core workflows in the Docker image`.
