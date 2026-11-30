# Dependabot bootstrap pip

```text
requirements-bootstrap.txt | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
```

## 1. What changed

Apply the Bootstrap pip requirement patch from Dependabot proposal #92 to requirements-bootstrap.txt.

## 2. Why

Carry the dependency update into a reviewed team commit with the per-commit evidence required by CONTRIBUTING.md.

## 3. How it works

The bootstrap installs pip 26.3 or later within the current major version before the developer dependencies.

## 4. How it was verified

Matched the changed lines and paths against the source commit. Run make setup and tests/security/test_bootstrap_pip.py to verify the installed version meets the new requirement.

## 5. Risks, edge cases, and what could break

The hosted checks use the pinned dependency during a fresh build. The maintainer reviews that evidence before merging.

## 6. Rollback / how to revert safely

Revert this update with a new help file if the new dependency causes a regression.

## 7. Traceability row

SE-5 and TQ-5. [Dependabot proposal #92](https://github.com/Jdsb06/SELab_project/pull/92). Original commit `72b5d19`. Local-check and the candidate CI verify the proposed patch. PENDING-HUMAN: Record independent review.

## 8. Suggested owner and Conventional Commit message

Suggested owner A. `chore(deps): update pip requirement from <27,>=26.2.2 to >=26.3,<27`.
