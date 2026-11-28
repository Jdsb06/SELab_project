# Dashboard Guide

## 1. What changed

Added annotated page screenshots, browser demo instructions, clean-checkout setup, remaining backend acceptance blockers and the R10 report with branch owners, commands and PR descriptions. Added explicit discrepancy tables and guide validation for 401/429/500 error paths.

Changed paths: `README.md`, `docs/demo-script.md`, `docs/images/dashboard/Ledger-chromium.png`, `docs/images/dashboard/Payments-chromium.png`, `docs/images/dashboard/Payouts-chromium.png`, `docs/images/dashboard/Reconciliation-chromium.png`, `docs/images/dashboard/Transfers-chromium.png`, `docs/images/dashboard/Wallets-chromium.png`, `docs/images/dashboard/Webhooks-chromium.png`, `docs/reports/day-6-dashboard-r10.md`, `docs/user-guide-dashboard.md`, `frontend/e2e/dashboard.spec.ts`, `frontend/src/Panels.tsx`, `frontend/src/pages.test.tsx`.

## 2. Why

EXT-9 makes the frozen FR-1 through FR-5 observable through documented HTTP operations. The change keeps integer minor units, provider boundaries and CLI-only seed funding. Inventing successful financial data or persisting credentials was rejected because it would misrepresent ledger correctness.

## 3. How it works

Added annotated page screenshots, browser demo instructions, clean-checkout setup, remaining backend acceptance blockers and the R10 report with branch owners, commands and PR descriptions. Added explicit discrepancy tables and guide validation for 401/429/500 error paths. Follow the controls from labelled input through the typed client to the existing API. Responses and problem errors drive visible state; the browser never writes ledger storage. Missing backend capabilities remain explicit acceptance blockers.

## 4. How it was verified

237 backend tests passed; frontend 14 tests, 98.34% lines and 86.20% branches. Chromium three e2e tests passed; the pipeline revision passed hosted Linux Chromium/Firefox and Docker smoke. Documentation links, actionlint and strict validators passed. The discrepancy-table regression first failed before implementation.

## 5. Risks, edge cases, and what could break

Backend extensions have independent activation requirements. A disabled or missing endpoint must display its actual failure. Keys must remain in memory and large minor-unit values must never pass through unsafe numeric conversion. Human review and full dashboard acceptance remain required.

## 6. Rollback / how to revert safely

Revert this task commit while retaining the preceding dependency branch. Disable EXT_DASHBOARD to hide static routes without deleting ledger history. Never delete committed financial entries or modify applied migrations to roll back a UI change.

## 7. Traceability row

| Requirement | Issue | PR | Test | Skill | Brain note |
| --- | --- | --- | --- | --- | --- |
| EXT-9, FR-1–FR-5, SE-7 | PENDING-HUMAN: Open EXT-9 issue | [PR #86](https://github.com/Jdsb06/SELab_project/pull/86) | 237 backend tests passed; frontend 14 tests, 98.34% lines and 86.20% branches. Chromium three e2e tests passed; the pipeline revision passed hosted Linux Chromium/Firefox and Docker smoke. Documentation links, actionlint and strict validators passed. The discrepancy-table regression first failed before implementation. | local-check | PENDING-HUMAN: Distill dashboard-guide decisions and record the AI session. |

## 8. Suggested owner and Conventional Commit message

Suggested owner B. Commit `docs(dashboard): dashboard guide`. The configured operator remains the actual author; a teammate independently reviews the change and explains the controls and failure cases in the live walkthrough.
