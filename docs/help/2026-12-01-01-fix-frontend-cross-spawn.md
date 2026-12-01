# Frontend cross spawn

```text
frontend/package-lock.json | 8864 ++++++++++++++++++++++----------------------
 1 file changed, 4432 insertions(+), 4432 deletions(-)
```

## 1. What changed

Update the locked transitive cross-spawn package from 7.0.6 to 7.1.2.

## 2. Why

The npm audit reported CVE-2026-137199 on the affected lockfile used by the Day 7 and operator-guide PRs.

## 3. How it works

Regenerate the lock with the compatible patched release. The package manifest and other locked package entries stay the same.

## 4. How it was verified

A clean npm install and npm audit reported zero findings. All 16 frontend unit tests, the production build and the bundle budget passed.

## 5. Risks, edge cases, and what could break

The package is transitive. Recheck the pinned version if its parent dependency changes.

## 6. Rollback / how to revert safely

Use a reviewed follow-up if this release regresses. Keep the lock on a version with the advisory fix.

## 7. Traceability row

NFR-3 and TQ-5. [Upstream advisory](https://github.com/advisories/GHSA-ghv9-86vm-4v8m) · [Dependencies PR #94](https://github.com/Jdsb06/SELab_project/pull/94).

## 8. Suggested owner and Conventional Commit message

Suggested owner A. `fix(deps): update the frontend cross-spawn lock`.
