# Dashboard Scaffold

## 1. What changed

Added pinned Vite React strict TypeScript, ESLint/Prettier, Vitest/Testing Library, Playwright/axe and Make targets. The committed lockfile resolves the browser toolchain; TypeScript 5.9.3 satisfies the generator and lint peer contracts.

Changed paths: `Makefile`, `frontend/.prettierignore`, `frontend/eslint.config.js`, `frontend/index.html`, `frontend/package-lock.json`, `frontend/package.json`, `frontend/src/main.tsx`, `frontend/src/scaffold.test.ts`, `frontend/src/setup.ts`, `frontend/tsconfig.json`, `frontend/vite.config.ts`.

## 2. Why

EXT-9 makes the frozen FR-1 through FR-5 observable through documented HTTP operations. The change keeps integer minor units, provider boundaries and CLI-only seed funding. Inventing successful financial data or persisting credentials was rejected because it would misrepresent ledger correctness.

## 3. How it works

Added pinned Vite React strict TypeScript, ESLint/Prettier, Vitest/Testing Library, Playwright/axe and Make targets. The committed lockfile resolves the browser toolchain; TypeScript 5.9.3 satisfies the generator and lint peer contracts. Follow the controls from labelled input through the typed client to the existing API. Responses and problem errors drive visible state; the browser never writes ledger storage. Missing backend capabilities remain explicit acceptance blockers.

## 4. How it was verified

npm run lint, npm run typecheck, npm test and npm run build passed in frontend; npm audit reported zero vulnerabilities.

## 5. Risks, edge cases, and what could break

Backend extensions have independent activation requirements. A disabled or missing endpoint must display its actual failure. Keys must remain in memory and large minor-unit values must never pass through unsafe numeric conversion. Human review and full dashboard acceptance remain required.

## 6. Rollback / how to revert safely

Revert this task commit while retaining the preceding dependency branch. Disable EXT_DASHBOARD to hide static routes without deleting ledger history. Never delete committed financial entries or modify applied migrations to roll back a UI change.

## 7. Traceability row

| Requirement | Issue | PR | Test | Skill | Brain note |
| --- | --- | --- | --- | --- | --- |
| EXT-9, FR-1–FR-5, SE-7 | PENDING-HUMAN: Open EXT-9 issue | [PR #78](https://github.com/Jdsb06/SELab_project/pull/78) | npm run lint, npm run typecheck, npm test and npm run build passed in frontend; npm audit reported zero vulnerabilities. | local-check | PENDING-HUMAN: Distill dashboard-scaffold decisions and record the AI session. |

## 8. Suggested owner and Conventional Commit message

Suggested owner B. Commit `chore(dashboard): dashboard scaffold`. The configured operator remains the actual author; a teammate independently reviews the change and explains the controls and failure cases in the live walkthrough.
