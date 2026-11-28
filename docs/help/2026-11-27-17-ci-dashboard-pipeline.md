# Dashboard Pipeline

## 1. What changed

Added named frontend lint/types/unit/build/audit/drift jobs and Chromium/Firefox e2e artifact collection. Added a 350000-byte bundle budget, frontend gates in make check and a Node-builder/Python-runtime Dockerfile with an updated restrictive build context.

Changed paths: `.dockerignore`, `.github/workflows/frontend.yml`, `Dockerfile`, `Makefile`, `frontend/budget.mjs`, `frontend/package.json`, `frontend/types-check.mjs`.

## 2. Why

EXT-9 makes the frozen FR-1 through FR-5 observable through documented HTTP operations. The change keeps integer minor units, provider boundaries and CLI-only seed funding. Inventing successful financial data or persisting credentials was rejected because it would misrepresent ledger correctness.

## 3. How it works

Added named frontend lint/types/unit/build/audit/drift jobs and Chromium/Firefox e2e artifact collection. Added a 350000-byte bundle budget, frontend gates in make check and a Node-builder/Python-runtime Dockerfile with an updated restrictive build context. Follow the controls from labelled input through the typed client to the existing API. Responses and problem errors drive visible state; the browser never writes ledger storage. Missing backend capabilities remain explicit acceptance blockers.

## 4. How it was verified

actionlint passed after verified binary checksum; make check passed all backend and frontend gates; bundle 243488 bytes; npm audit zero vulnerabilities. Docker runtime contains no Node stage. Local Docker daemon is unavailable; hosted builds remain required.

## 5. Risks, edge cases, and what could break

Backend extensions have independent activation requirements. A disabled or missing endpoint must display its actual failure. Keys must remain in memory and large minor-unit values must never pass through unsafe numeric conversion. Human review and full dashboard acceptance remain required.

## 6. Rollback / how to revert safely

Revert this task commit while retaining the preceding dependency branch. Disable EXT_DASHBOARD to hide static routes without deleting ledger history. Never delete committed financial entries or modify applied migrations to roll back a UI change.

## 7. Traceability row

| Requirement | Issue | PR | Test | Skill | Brain note |
| --- | --- | --- | --- | --- | --- |
| EXT-9, FR-1–FR-5, SE-7 | PENDING-HUMAN: Open EXT-9 issue | [PR #85](https://github.com/Jdsb06/SELab_project/pull/85) | actionlint passed after verified binary checksum; make check passed all backend and frontend gates; bundle 243488 bytes; npm audit zero vulnerabilities. Docker runtime contains no Node stage. Local Docker daemon is unavailable; hosted builds remain required. | local-check | PENDING-HUMAN: Distill dashboard-pipeline decisions and record the AI session. |

## 8. Suggested owner and Conventional Commit message

Suggested owner A. Commit `ci(dashboard): dashboard pipeline`. The configured operator remains the actual author; a teammate independently reviews the change and explains the controls and failure cases in the live walkthrough.
