# Dependabot codeql init

```text
.github/workflows/codeql.yml | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
```

## 1. What changed

Apply the CodeQL init action patch from Dependabot proposal #91 to .github/workflows/codeql.yml.

## 2. Why

Carry the dependency update into a reviewed team commit with the per-commit evidence required by CONTRIBUTING.md.

## 3. How it works

The initialization step uses the proposed CodeQL 4.39.5 pin, aligning it with the analysis step.

## 4. How it was verified

Matched the changed lines and paths against the source commit. Run actionlint and review the hosted CodeQL job on the replacement PR.

## 5. Risks, edge cases, and what could break

The hosted checks use the pinned dependency during a fresh build. The maintainer reviews that evidence before merging.

## 6. Rollback / how to revert safely

Revert this update with a new help file if the new dependency causes a regression.

## 7. Traceability row

SE-5 and TQ-5. [Dependabot proposal #91](https://github.com/Jdsb06/SELab_project/pull/91). Original commit `7c215aa`. Local-check and the candidate CI verify the proposed patch. PENDING-HUMAN: Record independent review.

## 8. Suggested owner and Conventional Commit message

Suggested owner D. `ci(deps): bump github/codeql-action/init from 4.39.4 to 4.39.5`.
