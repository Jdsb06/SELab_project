# Dependabot dashboard node image

```text
Dockerfile | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
```

## 1. What changed

Apply the Dashboard build image patch from Dependabot proposal #89 to Dockerfile.

## 2. Why

Carry the dependency update into a reviewed team commit with the per-commit evidence required by CONTRIBUTING.md.

## 3. How it works

The dashboard build stage uses node:26-slim. The Python runtime stage is unchanged.

## 4. How it was verified

Compared the staged dependency patch byte for byte with the source commit. The hosted Docker smoke job on the source proposal passed. Review the lockfile build and image smoke results on the replacement PR.

## 5. Risks, edge cases, and what could break

The hosted checks use the pinned dependency during a fresh build. The maintainer reviews that evidence before merging.

## 6. Rollback / how to revert safely

Revert this update with a new help file if the new dependency causes a regression.

## 7. Traceability row

SE-5 and TQ-5. [Dependabot proposal #89](https://github.com/Jdsb06/SELab_project/pull/89). Original commit `903fa93`. Local-check and the candidate CI verify the proposed patch. PENDING-HUMAN: Record independent review.

## 8. Suggested owner and Conventional Commit message

Suggested owner B. `build(deps): bump node from 24-slim to 26-slim`.
