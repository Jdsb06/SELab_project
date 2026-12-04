# Verification setup

```text
README.md | 11 +++++++++--
 1 file changed, 9 insertions(+), 2 deletions(-)
```

## 1. What changed

`README.md` now lists the locked frontend setup required before the full verification command. It also gives the existing backend-only targets for a machine without Node.js.

## 2. Why

NFR-6 calls for reproducible local verification. Since `make check` now includes dashboard targets, the older Python-only setup was insufficient before that command. Making the frontend dependency installation explicit keeps the documented verification gate aligned with the checked-in Makefile.

## 3. How it works

Run `make setup` for the Python environment and `make fe-setup` to install the frontend lockfile. Then run `make check` for backend and frontend or `make lint type cov build` for backend checks and a wheel. The workflow pins the Node major version used in CI.

## 4. How it was verified

A clean worktree ran `make setup`, `make fe-setup` and `make check`; the frontend tests, build and type drift checks passed. `python -m tools.check_docs` validated the edited README in the generated docs tree.

## 5. Risks, edge cases, and what could break

An unsupported Node release or unavailable npm registry can block the full check during setup. The backend-only command still performs the existing backend coverage gate and wheel build.

## 6. Rollback / how to revert safely

Revert this commit to restore the prior README verification section. The actual Make targets and dependency lockfiles are independent of this documentation change.

## 7. Traceability row

| Requirement | Issue | PR | Test | Skill | Brain note |
| --- | --- | --- | --- | --- | --- |
| NFR-6, SE-7 | [#11](https://github.com/Jdsb06/SELab_project/issues/11) | PENDING-HUMAN: Link the operator guide review. | `make check` in a fresh worktree | [local-check](../../skills/local-check/SKILL.md) | PENDING-HUMAN: Record a fresh setup and explain the optional frontend dependencies. |

## 8. Suggested owner and Conventional Commit message

Suggested owner C with A reviewing the fresh-worktree commands. Commit `docs(setup): document clean-clone verification prerequisites`.
