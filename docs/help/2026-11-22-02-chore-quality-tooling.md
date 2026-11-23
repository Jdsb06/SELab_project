# Local quality gates

## 1. What changed

Configured Ruff linting and formatting, strict mypy, and a 90% line and branch coverage gate over the app and tools. Added local pre-commit checks for formatting, types, staged secrets and the help file, plus a Conventional Commit message checker.

## 2. Why

TQ-8 and NFR-6 need reusable quality checks that teams can run before opening a PR. NFR-3 calls for secret detection. The local hooks call the project toolchain to keep their checks aligned with Make. CI remains necessary because developers control their local hooks.

## 3. How it works

Make runs static checks before invoking pytest with coverage. Coverage reads its source and threshold from project configuration. Pre-commit inspects the staged diff and runs Gitleaks with redaction. The commit-msg hook extracts the first meaningful message line and checks the allowed type, optional scope, marker and description.

## 4. How it was verified

Run `make check`, `make build`, and `.venv/bin/pre-commit validate-config`. Unit tests exercise scoped, breaking and invalid Conventional Commit subjects. The accepted and rejected message-file cases check both exit status paths.

## 5. Risks, edge cases, and what could break

Hooks need the default virtual environment and Gitleaks on PATH. A verbatim Git-generated revert subject will fail the hook. Use a Conventional Commit revert subject and include an explanation in its body.

## 6. Rollback / how to revert safely

Restore the previous hook configuration and coverage settings through a reviewed revert. Developers can reinstall hooks after switching revisions. Preserve the coverage threshold when updating tools.

## 7. Traceability row

| Requirement | Issue | PR | Test | Skill | Brain note |
| --- | --- | --- | --- | --- | --- |
| TQ-8, NFR-3, NFR-6 | [#24](https://github.com/Jdsb06/SELab_project/issues/24), [#8](https://github.com/Jdsb06/SELab_project/issues/8), [#11](https://github.com/Jdsb06/SELab_project/issues/11) | [Day 1 PR](https://github.com/Jdsb06/SELab_project/pulls?q=is%3Apr+head%3Achore%2Fquality-tooling) | tests/unit/test_commitlint.py, make check | local-check (Stage 2) | PENDING-HUMAN: Record local quality commands and the rationale for the coverage gate. |

## 8. Suggested owner and Conventional Commit message

Suggested owner A can walk through the staged and message hooks. Commit message `chore: configure local quality gates`.
