# Dependabot setup node

```text
.github/workflows/ci.yml       | 2 +-
 .github/workflows/frontend.yml | 4 ++--
 2 files changed, 3 insertions(+), 3 deletions(-)
```

## 1. What changed

Apply the GitHub Actions setup-node patch from Dependabot proposal #93 to .github/workflows/ci.yml and .github/workflows/frontend.yml.

## 2. Why

Carry the dependency update into a reviewed team commit with the per-commit evidence required by CONTRIBUTING.md.

## 3. How it works

The three setup-node uses move to the proposed v7.1.0 pin. Their Node version and cache inputs are retained.

## 4. How it was verified

Matched the changed lines and paths against the source commit. Run actionlint, make check and the documentation renderer. Review the hosted setup-node steps on the replacement PR.

## 5. Risks, edge cases, and what could break

The hosted checks use the pinned dependency during a fresh build. The maintainer reviews that evidence before merging.

## 6. Rollback / how to revert safely

Revert this update with a new help file if the new dependency causes a regression.

## 7. Traceability row

SE-5 and TQ-5. [Dependabot proposal #93](https://github.com/Jdsb06/SELab_project/pull/93). Original commit `fc95ae1`. Local-check and the candidate CI verify the proposed patch. PENDING-HUMAN: Record independent review.

## 8. Suggested owner and Conventional Commit message

Suggested owner B. `ci(deps): bump actions/setup-node from 4.4.0 to 7.1.0`.
