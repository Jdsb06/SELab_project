# Bootstrap pip

```text
.dockerignore                           |  1 +
 .github/actions/setup-python/action.yml |  4 +++-
 Dockerfile                              |  5 +++--
 Makefile                                |  1 +
 pyproject.toml                          |  1 +
 requirements-bootstrap.txt              |  1 +
 tests/security/test_bootstrap_pip.py    | 12 ++++++++++++
 7 files changed, 22 insertions(+), 3 deletions(-)
```

## 1. What changed

Make setup and the runtime Docker image now upgrade pip to the version range in requirements-bootstrap.txt before installing the project. The CI Python setup action keys its pip cache on that file. The security regression checks the installed pip against the shared requirement.

## 2. Why

NFR-3 and TQ-8 require a patched install tool and retained regression evidence. The Linux base seeded pip 25.0.1, which pip-audit flagged even though the ledger's runtime dependencies passed. Excluding pip from the audit would leave the vulnerable version in the import and build toolchain. A shared requirement keeps development, CI, and Docker consistent.

## 3. How it works

Python creates a virtual environment with its bundled pip. Make upgrades it from the shared requirement before installing project dependencies. Docker uses the same requirement in its install layer and then switches to the unprivileged runtime user. The regression reads installed metadata and fails whenever the active environment falls outside the requirement.

## 4. How it was verified

Run `make setup`, `make check`, `make build`, `actionlint`, and `.venv/bin/python -m pip_audit --local --skip-editable`. On the original Linux image, `python -m pytest -q tests/security/test_bootstrap_pip.py` failed with pip 25.0.1. In a clean patched Linux amd64 container, all 23 tests passed, the wheel built, and pip-audit reported no known vulnerabilities. The development environment and runtime image both installed pip 26.3. Build the runtime image, check `python -m pip --version` in the image, then run the HTTP smoke script.

## 5. Risks, edge cases, and what could break

Setup requires package index access to upgrade stale copies. The upper bound keeps a future major pip change an explicit decision. Advisory databases evolve, so a later audit may require raising the shared floor.

## 6. Rollback / how to revert safely

Keep a patched pip while reverting any integration changes. If a release breaks package installation, update the constraint to another audited version and repeat the clean-environment, runtime health, and wheel checks.

## 7. Traceability row

| Requirement | Issue | PR | Test | Skill | Brain note |
| --- | --- | --- | --- | --- | --- |
| NFR-3, TQ-8 | [#54](https://github.com/Jdsb06/SELab_project/issues/54) | [Bootstrap pip PR](https://github.com/Jdsb06/SELab_project/pulls?q=is%3Apr+head%3Afix%2Fbootstrap-pip) | tests/security/test_bootstrap_pip.py and Linux pip-audit | local-check (Stage 2) | PENDING-HUMAN: Capture the Linux pip audit finding, retained regression, and clean rerun in the Day 1 evidence. |

## 8. Suggested owner and Conventional Commit message

Suggested owner A walks through the failing Linux regression and the patched bootstrap. Commit message `fix(build): upgrade pip during environment bootstrap`.
