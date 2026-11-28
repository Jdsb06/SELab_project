# Dashboard Ext9

## 1. What changed

Amended SRS v1.2 for pages, accessibility, memory-only credentials, safe amounts and feature-off serving. Added ADR 0013 and traceability with pending human citations. This commit changes documentation only.

Changed paths: `docs/adr/0013-dashboard-stack.md`, `docs/srs/SRS-1.2-amendment.md`, `docs/traceability.md`.

## 2. Why

EXT-9 makes the frozen FR-1 through FR-5 observable through documented HTTP operations. The change keeps integer minor units, provider boundaries and CLI-only seed funding. Inventing successful financial data or persisting credentials was rejected because it would misrepresent ledger correctness.

## 3. How it works

Amended SRS v1.2 for pages, accessibility, memory-only credentials, safe amounts and feature-off serving. Added ADR 0013 and traceability with pending human citations. This commit changes documentation only. Follow the controls from labelled input through the typed client to the existing API. Responses and problem errors drive visible state; the browser never writes ledger storage. Missing backend capabilities remain explicit acceptance blockers.

## 4. How it was verified

Baseline core checks passed on d68b98d; documentation links and help structure are validated by repository tools.

## 5. Risks, edge cases, and what could break

Backend extensions have independent activation requirements. A disabled or missing endpoint must display its actual failure. Keys must remain in memory and large minor-unit values must never pass through unsafe numeric conversion. Human review and full dashboard acceptance remain required.

## 6. Rollback / how to revert safely

Revert this task commit while retaining the preceding dependency branch. Disable EXT_DASHBOARD to hide static routes without deleting ledger history. Never delete committed financial entries or modify applied migrations to roll back a UI change.

## 7. Traceability row

| Requirement | Issue | PR | Test | Skill | Brain note |
| --- | --- | --- | --- | --- | --- |
| EXT-9, FR-1–FR-5, SE-7 | PENDING-HUMAN: Open EXT-9 issue | [PR #77](https://github.com/Jdsb06/SELab_project/pull/77) | Baseline core checks passed on d68b98d; documentation links and help structure are validated by repository tools. | local-check | PENDING-HUMAN: Distill dashboard-ext9 decisions and record the AI session. |

## 8. Suggested owner and Conventional Commit message

Suggested owner A. Commit `docs(dashboard): dashboard ext9`. The configured operator remains the actual author; a teammate independently reviews the change and explains the controls and failure cases in the live walkthrough.
