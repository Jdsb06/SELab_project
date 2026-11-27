# Dashboard Shell

## 1. What changed

Added responsive navigation, hash routing, memory-only credentials, light/dark theme, an error boundary and a backend health banner. Labels and skip navigation provide keyboard access.

Changed paths: `frontend/src/App.test.tsx`, `frontend/src/App.tsx`, `frontend/src/api.test.ts`, `frontend/src/main.tsx`, `frontend/src/style.css`, `frontend/src/ui.tsx`.

## 2. Why

EXT-9 makes the frozen FR-1 through FR-5 observable through documented HTTP operations. The change keeps integer minor units, provider boundaries and CLI-only seed funding. Inventing successful financial data or persisting credentials was rejected because it would misrepresent ledger correctness.

## 3. How it works

Added responsive navigation, hash routing, memory-only credentials, light/dark theme, an error boundary and a backend health banner. Labels and skip navigation provide keyboard access. Follow the controls from labelled input through the typed client to the existing API. Responses and problem errors drive visible state; the browser never writes ledger storage. Missing backend capabilities remain explicit acceptance blockers.

## 4. How it was verified

Frontend build and six tests passed, including credential clearing and theme switching. No storage API holds credentials.

## 5. Risks, edge cases, and what could break

Backend extensions have independent activation requirements. A disabled or missing endpoint must display its actual failure. Keys must remain in memory and large minor-unit values must never pass through unsafe numeric conversion. Human review and full dashboard acceptance remain required.

## 6. Rollback / how to revert safely

Revert this task commit while retaining the preceding dependency branch. Disable EXT_DASHBOARD to hide static routes without deleting ledger history. Never delete committed financial entries or modify applied migrations to roll back a UI change.

## 7. Traceability row

| Requirement | Issue | PR | Test | Skill | Brain note |
| --- | --- | --- | --- | --- | --- |
| EXT-9, FR-1–FR-5, SE-7 | PENDING-HUMAN: Open EXT-9 issue | [PR #80](https://github.com/Jdsb06/SELab_project/pull/80) | Frontend build and six tests passed, including credential clearing and theme switching. No storage API holds credentials. | local-check | PENDING-HUMAN: Distill dashboard-shell decisions and record the AI session. |

## 8. Suggested owner and Conventional Commit message

Suggested owner D. Commit `feat(dashboard): dashboard shell`. The configured operator remains the actual author; a teammate independently reviews the change and explains the controls and failure cases in the live walkthrough.
