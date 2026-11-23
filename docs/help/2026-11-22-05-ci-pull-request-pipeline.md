# Pull request pipeline

```text
.dockerignore                           |   8 ++
 .github/actions/setup-python/action.yml |  16 +++
 .github/workflows/ci.yml                | 170 ++++++++++++++++++++++++++++++++
 Dockerfile                              |  11 +++
 scripts/ci-revision.sh                  |  25 +++++
 scripts/smoke-image.sh                  |  21 ++++
 6 files changed, 251 insertions(+)
```

## 1. What changed

Added ten independent CI jobs, a Python setup action, a range selection script, a non-root runtime Dockerfile, and a container smoke test. The test matrix builds a wheel and uploads coverage for Python 3.12. Gitleaks and actionlint are installed from pinned releases with checksum verification.

## 2. Why

TQ-5 and SRS §6.4 require repeatable checks on pushes and pull requests. A single combined job would obscure which gate failed. Separate jobs establish named statuses for branch protection. A pinned standalone Gitleaks binary supports read-only and fork contexts without needing an action license token.

## 3. How it works

GitHub cancels superseded runs for the same ref or PR. Each job uses read-only checkout without persisted credentials. The commit checks use full history and select the introduced commit range from trusted event fields. The Docker job builds an image, starts a short-lived local container on an ephemeral loopback port, and checks the HTTP response.

## 4. How it was verified

Run `actionlint`, `make check`, `make build`, `gitleaks git --log-opts=HEAD --redact`, and `python -m pip_audit --local --skip-editable` from the project environment. For the running image use `docker build --pull --tag financial-ledger:ci .` and `bash scripts/smoke-image.sh financial-ledger:ci`. The smoke script expects HTTP 200 and the exact JSON status.

## 5. Risks, edge cases, and what could break

CI depends on available package registries and advisory services. The in-memory SQLite setting is reserved for the future provider because Day 1 exercises no DB code. Pending human citations and missing navigation display warnings. An actual project schema or broken link is a failing validation.

## 6. Rollback / how to revert safely

Before removing or renaming a required job, coordinate the branch protection check configuration. Revert the workflow and helper scripts together. The smoke script removes its temporary container automatically.

## 7. Traceability row

| Requirement | Issue | PR | Test | Skill | Brain note |
| --- | --- | --- | --- | --- | --- |
| TQ-5, TQ-8, NFR-3, NFR-5, NFR-6 | [#21](https://github.com/Jdsb06/SELab_project/issues/21), [#24](https://github.com/Jdsb06/SELab_project/issues/24), [#8](https://github.com/Jdsb06/SELab_project/issues/8), [#10](https://github.com/Jdsb06/SELab_project/issues/10), [#11](https://github.com/Jdsb06/SELab_project/issues/11) | [Day 1 PR](https://github.com/Jdsb06/SELab_project/pulls?q=is%3Apr+head%3Aci%2Fpull-request-pipeline) | CI jobs, tests/integration/test_health.py | local-check (Stage 2) | PENDING-HUMAN: Capture CI status enforcement and image smoke evidence. |

## 8. Suggested owner and Conventional Commit message

Suggested owner A can walk through the CI event and the coverage and Docker outputs. Commit message `ci: gate pull requests and pushes`.
