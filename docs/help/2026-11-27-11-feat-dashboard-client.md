# Dashboard Client

## 1. What changed

Generated OpenAPI types and added the request-ID fetch client with lossless JSON numbers, problem errors and Retry-After metadata. Added checked BigInt parsing and exact minor-unit formatting.

Changed paths: `frontend/src/api.test.ts`, `frontend/src/api.ts`, `frontend/src/generated.ts`, `frontend/src/money.test.ts`, `frontend/src/money.ts`.

## 2. Why

EXT-9 makes the frozen FR-1 through FR-5 observable through documented HTTP operations. The change keeps integer minor units, provider boundaries and CLI-only seed funding. Inventing successful financial data or persisting credentials was rejected because it would misrepresent ledger correctness.

## 3. How it works

Generated OpenAPI types and added the request-ID fetch client with lossless JSON numbers, problem errors and Retry-After metadata. Added checked BigInt parsing and exact minor-unit formatting. Follow the controls from labelled input through the typed client to the existing API. Responses and problem errors drive visible state; the browser never writes ledger storage. Missing backend capabilities remain explicit acceptance blockers.

## 4. How it was verified

Vitest passed boundary, invalid amount, lossless parsing, network failure and 429 tests; strict types and build passed. The amount test first failed because the utility was absent.

## 5. Risks, edge cases, and what could break

Backend extensions have independent activation requirements. A disabled or missing endpoint must display its actual failure. Keys must remain in memory and large minor-unit values must never pass through unsafe numeric conversion. Human review and full dashboard acceptance remain required.

## 6. Rollback / how to revert safely

Revert this task commit while retaining the preceding dependency branch. Disable EXT_DASHBOARD to hide static routes without deleting ledger history. Never delete committed financial entries or modify applied migrations to roll back a UI change.

## 7. Traceability row

| Requirement | Issue | PR | Test | Skill | Brain note |
| --- | --- | --- | --- | --- | --- |
| EXT-9, FR-1–FR-5, SE-7 | PENDING-HUMAN: Open EXT-9 issue | [PR #79](https://github.com/Jdsb06/SELab_project/pull/79) | Vitest passed boundary, invalid amount, lossless parsing, network failure and 429 tests; strict types and build passed. The amount test first failed because the utility was absent. | local-check | PENDING-HUMAN: Distill dashboard-client decisions and record the AI session. |

## 8. Suggested owner and Conventional Commit message

Suggested owner C. Commit `feat(dashboard): dashboard client`. The configured operator remains the actual author; a teammate independently reviews the change and explains the controls and failure cases in the live walkthrough.
