# Dashboard Acceptance

## 1. What changed

Added every-page component interaction coverage, a disposable real-backend browser harness, Chromium/Firefox projects, axe scans, replay/conflict/concurrency/reversal/corruption scenarios, feature-off/CSP tests and static serving. Kept test-only fixture routes outside the shipped app.

Changed paths: `.env.example`, `.gitignore`, `app/main.py`, `frontend/e2e/dashboard.spec.ts`, `frontend/playwright.config.ts`, `frontend/src/Transfers.tsx`, `frontend/src/pages.test.tsx`, `tests/e2e/dashboard_server.py`, `tests/integration/test_dashboard.py`.

## 2. Why

EXT-9 makes the frozen FR-1 through FR-5 observable through documented HTTP operations. The change keeps integer minor units, provider boundaries and CLI-only seed funding. Inventing successful financial data or persisting credentials was rejected because it would misrepresent ledger correctness.

## 3. How it works

Added every-page component interaction coverage, a disposable real-backend browser harness, Chromium/Firefox projects, axe scans, replay/conflict/concurrency/reversal/corruption scenarios, feature-off/CSP tests and static serving. Kept test-only fixture routes outside the shipped app. Follow the controls from labelled input through the typed client to the existing API. Responses and problem errors drive visible state; the browser never writes ledger storage. Missing backend capabilities remain explicit acceptance blockers.

## 4. How it was verified

make check passed 237 backend tests and 14 frontend tests; frontend lines 98.33%, branches 85.81%. Chromium passed both e2e scenarios with no serious/critical axe findings. Local Firefox could not start its profile; the enabled Firefox CI project remains required and unskipped.

## 5. Risks, edge cases, and what could break

Backend extensions have independent activation requirements. A disabled or missing endpoint must display its actual failure. Keys must remain in memory and large minor-unit values must never pass through unsafe numeric conversion. Human review and full dashboard acceptance remain required.

## 6. Rollback / how to revert safely

Revert this task commit while retaining the preceding dependency branch. Disable EXT_DASHBOARD to hide static routes without deleting ledger history. Never delete committed financial entries or modify applied migrations to roll back a UI change.

## 7. Traceability row

| Requirement | Issue | PR | Test | Skill | Brain note |
| --- | --- | --- | --- | --- | --- |
| EXT-9, FR-1–FR-5, SE-7 | PENDING-HUMAN: Open EXT-9 issue | [PR #84](https://github.com/Jdsb06/SELab_project/pull/84) | make check passed 237 backend tests and 14 frontend tests; frontend lines 98.33%, branches 85.81%. Chromium passed both e2e scenarios with no serious/critical axe findings. Local Firefox could not start its profile; the enabled Firefox CI project remains required and unskipped. | local-check | PENDING-HUMAN: Distill dashboard-acceptance decisions and record the AI session. |

## 8. Suggested owner and Conventional Commit message

Suggested owner D. Commit `test(dashboard): dashboard acceptance`. The configured operator remains the actual author; a teammate independently reviews the change and explains the controls and failure cases in the live walkthrough.
