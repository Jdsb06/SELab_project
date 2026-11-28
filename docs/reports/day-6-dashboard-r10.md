# Day 6 dashboard report (R10)

27 November 2026 · Team Bhole Chature

## Built scope

Implemented EXT-9 amendment/ADR, pinned React/Vite frontend, generated API types, lossless money response parsing, memory-only credentials, responsive shell, wallet/transfer demonstrations, transaction inspection/reversals, reconciliation and payment lifecycle, static serving/CSP, tests, CI, Docker and annotated docs. Core money effects stay behind existing API/provider boundaries. Dashboard defaults off.

The complete assignment is **not yet accepted**: backend EXT-7 history/statements, payout settlement and delivery/replay are missing. Those panels state the limitation explicitly. No placeholder is represented as successful financial work. The outstanding scope decision was requested while independent frontend work continued.

## Branches, commits and suggested owners

| Branch | Commit | Owner |
| --- | --- | --- |
| docs/dashboard-ext9 | aa40ef0 | A |
| chore/dashboard-scaffold | 343205b | B |
| feat/dashboard-client | 3f16d90 | C |
| feat/dashboard-shell | 5bae057 | D |
| feat/dashboard-wallets | 10e3e5c | A |
| feat/dashboard-ledger | 2983a60 | B |
| feat/dashboard-panels | 728a1ea | C |
| test/dashboard-acceptance | faaa1fa | D |
| ci/dashboard-pipeline | c8d44a5 | A |
| docs/dashboard-guide | This guide commit | B |

Owners rotate A/B/C/D (3/3/2/2 proposed). Actual commit authorship remains the configured operator. Each task commit adds one eight-section help file and refreshes the index. The stack depends on docs/merchant-handoff and its unmerged merchant prerequisite PRs; it is not on main.

## Verification

| Check | Observed result |
| --- | --- |
| make check | Passed: 237 backend tests, 96.66% backend coverage; 14 frontend tests, 98.34% lines and 86.20% branches; lint, strict types, build and generated type drift passed. |
| Chromium browser tests | Three passed: pages/axe, real replay/conflict/concurrency/reversal/corrupt reconciliation, and 401/429/500 handling. |
| axe | Zero serious/critical violations across all seven pages in Chromium. |
| Firefox local | Failed before executing tests: profile folder launch error; still enabled and unskipped in hosted CI. |
| npm audit --audit-level=moderate | Zero vulnerabilities. |
| Bundle | 244087 bytes against 350000-byte limit. |
| actionlint | Passed with checksum-verified 1.7.11 binary. |
| Strict skill and brain validators | Passed; brain files unchanged. |
| Docker local | Daemon unavailable. Hosted multi-stage build and smoke are required. |

Reproduce with make fe-setup, make check, make fe-e2e and make build. Frontend coverage thresholds remain 85% for lines/statements/functions/branches. Backend threshold remains 90%. No test was skipped or xfailed. Browser tests start a new temporary SQLite database and a separate loopback server; corruption and funding fixtures live only under tests/e2e and are not in the deployed image.

CI jobs include fe-lint, fe-typecheck, fe-unit, fe-build/budget, npm-audit, types-drift and fe-e2e (Chromium/Firefox) plus existing backend jobs. Screenshots and traces are CI artifacts. Hosted pipeline revision CI passed: [frontend including both browsers](https://github.com/Jdsb06/SELab_project/actions/runs/46043536130) and [backend including Docker](https://github.com/Jdsb06/SELab_project/actions/runs/46043536028). Results must also be checked on the final guide head; pending jobs are not recorded as passes.

## Requirement coverage

| Requirement | Evidence / remaining acceptance |
| --- | --- |
| EXT-9 serving/activation/security | tests/integration/test_dashboard.py proves disabled /app/assets are 404, core wallet routes remain functional, and enabled responses have no-inline-script CSP. |
| FR-1 | Real wallet creation and integer-safe balance display; terminal-only seed hint. |
| FR-2, FR-3 | Preserved payload/key replay, changed amount conflict, two independent concurrent requests; real Chromium acceptance. |
| FR-4 | Transaction lookup, original/reversal links and explicit confirmation/rejection. Full paginated explorer, filters and statements remain blocked by missing EXT-7 backend. |
| FR-5 | Explicit pass/fail totals and discrepancy records; errors clear old results. Corruption fixture proves failed reconciliation does not render pass. |
| EXT-2–EXT-4 | Merchant-key payment creation, confirmation/hold, capture, cancel and refund; balances from the scoped merchant API. |
| EXT-5–EXT-7 | Missing backend capabilities block payout settlement, delivery log/replay, and statements. Disabled controls and notices remain honest blockers. |
| TQ, NFR, SE | Unit/component, real-backend browser, amount boundaries, accessibility, strict types, OpenAPI drift, CSP, coverage, bundle/audit and provider boundary checks. Full acceptance still requires backend gaps and final CI. |

## Human TODOs

- Review the dependency stack independently; do not merge without required human approval and green final CI. Confirm branch protection contexts for new frontend jobs.
- Open EXT-9 issues and record UI feedback from manual click-throughs.
- PENDING-HUMAN: Distill dashboard stack, serving model and feature-off decisions for ADR 0013.
- PENDING-HUMAN: Distill memory-only credentials, lossless integer handling, accessibility and idempotency-demo decisions for task help citations.
- PENDING-HUMAN: Record the significant AI session and source-document waiver; each teammate rehearses all idempotency buttons and records skill runs/review in human-authored notes.
- Decide and deliver missing history/statements, payouts and webhook log/replay APIs; validate those panels before claiming full Day 6 done.

## Risks and next prompt assumptions

Current local preview is http://127.0.0.1:8010/app, using a disposable database. Protected panels require configured keys; no credentials are printed in this report. UI can create real simulated financial effects through the API. Confirmation and concurrent demos require the documented funding conditions. The pipeline revision passed hosted Linux Chromium/Firefox e2e and Docker smoke; local Firefox profile launch remains an environment limitation. Final guide-head CI must also pass.

The next session must use the dashboard guide branch or the reviewed merged stack, not assume drafts are main. Full Day 6 definition of done remains open for missing backend APIs and any failed final CI. The existing untracked root SRS PDF and all brain files were preserved. See the annotated user guide and demo script for operator steps.

## Exact Git and PR workflow

The branches were created in the listed order. For each task, stage its changes, use tools.new_help, fill all eight sections, stage docs/help and commit with its Conventional Commit subject. Push/review commands follow; preserve individual commit/help evidence when merging approved dependencies.

```sh
git push origin docs/dashboard-ext9
gh pr create --draft --base docs/merchant-handoff --head docs/dashboard-ext9 --title "docs(dashboard): dashboard ext9" --body-file /tmp/docs-dashboard-ext9-pr.md
```

PR body for docs/dashboard-ext9:

## Summary

Implement the dashboard-ext9 task for the EXT-9 dashboard. Dependent stack; preserve ledger and seed semantics. Missing backend functionality remains an acceptance blocker.

## Requirements and issue

EXT-9, FR-1 through FR-5, TQ and SE-7. PENDING-HUMAN: Link the EXT-9 tracking issue.

## Verification

Use make check, make fe-e2e, make build, actionlint and strict validators. Observed final local results and environment limitations are recorded above; CI on the exact head remains required.

## Commit help

See the numbered task help file linked from docs/help/README.md.

## AI assistance

Codex drafted the frontend, tests and documentation. Human reviewers own every merged line and must author the vault evidence. No brain files were edited.

## Reviewer checklist

- [ ] I reviewed each change and can explain it in a live walkthrough.
- [ ] Requirement, issue, PR, test, skill and brain links are current, or human follow-ups are explicit.
- [ ] Tests and CI agree with the stated outcome.
- [ ] Money, provider, security and append-only constraints were checked.
- [ ] Human-owned vault evidence and required review are complete.

```sh
git push origin chore/dashboard-scaffold
gh pr create --draft --base docs/dashboard-ext9 --head chore/dashboard-scaffold --title "chore(dashboard): dashboard scaffold" --body-file /tmp/chore-dashboard-scaffold-pr.md
```

PR body for chore/dashboard-scaffold:

## Summary

Implement the dashboard-scaffold task for the EXT-9 dashboard. Dependent stack; preserve ledger and seed semantics. Missing backend functionality remains an acceptance blocker.

## Requirements and issue

EXT-9, FR-1 through FR-5, TQ and SE-7. PENDING-HUMAN: Link the EXT-9 tracking issue.

## Verification

Use make check, make fe-e2e, make build, actionlint and strict validators. Observed final local results and environment limitations are recorded above; CI on the exact head remains required.

## Commit help

See the numbered task help file linked from docs/help/README.md.

## AI assistance

Codex drafted the frontend, tests and documentation. Human reviewers own every merged line and must author the vault evidence. No brain files were edited.

## Reviewer checklist

- [ ] I reviewed each change and can explain it in a live walkthrough.
- [ ] Requirement, issue, PR, test, skill and brain links are current, or human follow-ups are explicit.
- [ ] Tests and CI agree with the stated outcome.
- [ ] Money, provider, security and append-only constraints were checked.
- [ ] Human-owned vault evidence and required review are complete.

```sh
git push origin feat/dashboard-client
gh pr create --draft --base chore/dashboard-scaffold --head feat/dashboard-client --title "feat(dashboard): dashboard client" --body-file /tmp/feat-dashboard-client-pr.md
```

PR body for feat/dashboard-client:

## Summary

Implement the dashboard-client task for the EXT-9 dashboard. Dependent stack; preserve ledger and seed semantics. Missing backend functionality remains an acceptance blocker.

## Requirements and issue

EXT-9, FR-1 through FR-5, TQ and SE-7. PENDING-HUMAN: Link the EXT-9 tracking issue.

## Verification

Use make check, make fe-e2e, make build, actionlint and strict validators. Observed final local results and environment limitations are recorded above; CI on the exact head remains required.

## Commit help

See the numbered task help file linked from docs/help/README.md.

## AI assistance

Codex drafted the frontend, tests and documentation. Human reviewers own every merged line and must author the vault evidence. No brain files were edited.

## Reviewer checklist

- [ ] I reviewed each change and can explain it in a live walkthrough.
- [ ] Requirement, issue, PR, test, skill and brain links are current, or human follow-ups are explicit.
- [ ] Tests and CI agree with the stated outcome.
- [ ] Money, provider, security and append-only constraints were checked.
- [ ] Human-owned vault evidence and required review are complete.

```sh
git push origin feat/dashboard-shell
gh pr create --draft --base feat/dashboard-client --head feat/dashboard-shell --title "feat(dashboard): dashboard shell" --body-file /tmp/feat-dashboard-shell-pr.md
```

PR body for feat/dashboard-shell:

## Summary

Implement the dashboard-shell task for the EXT-9 dashboard. Dependent stack; preserve ledger and seed semantics. Missing backend functionality remains an acceptance blocker.

## Requirements and issue

EXT-9, FR-1 through FR-5, TQ and SE-7. PENDING-HUMAN: Link the EXT-9 tracking issue.

## Verification

Use make check, make fe-e2e, make build, actionlint and strict validators. Observed final local results and environment limitations are recorded above; CI on the exact head remains required.

## Commit help

See the numbered task help file linked from docs/help/README.md.

## AI assistance

Codex drafted the frontend, tests and documentation. Human reviewers own every merged line and must author the vault evidence. No brain files were edited.

## Reviewer checklist

- [ ] I reviewed each change and can explain it in a live walkthrough.
- [ ] Requirement, issue, PR, test, skill and brain links are current, or human follow-ups are explicit.
- [ ] Tests and CI agree with the stated outcome.
- [ ] Money, provider, security and append-only constraints were checked.
- [ ] Human-owned vault evidence and required review are complete.

```sh
git push origin feat/dashboard-wallets
gh pr create --draft --base feat/dashboard-shell --head feat/dashboard-wallets --title "feat(dashboard): dashboard wallets" --body-file /tmp/feat-dashboard-wallets-pr.md
```

PR body for feat/dashboard-wallets:

## Summary

Implement the dashboard-wallets task for the EXT-9 dashboard. Dependent stack; preserve ledger and seed semantics. Missing backend functionality remains an acceptance blocker.

## Requirements and issue

EXT-9, FR-1 through FR-5, TQ and SE-7. PENDING-HUMAN: Link the EXT-9 tracking issue.

## Verification

Use make check, make fe-e2e, make build, actionlint and strict validators. Observed final local results and environment limitations are recorded above; CI on the exact head remains required.

## Commit help

See the numbered task help file linked from docs/help/README.md.

## AI assistance

Codex drafted the frontend, tests and documentation. Human reviewers own every merged line and must author the vault evidence. No brain files were edited.

## Reviewer checklist

- [ ] I reviewed each change and can explain it in a live walkthrough.
- [ ] Requirement, issue, PR, test, skill and brain links are current, or human follow-ups are explicit.
- [ ] Tests and CI agree with the stated outcome.
- [ ] Money, provider, security and append-only constraints were checked.
- [ ] Human-owned vault evidence and required review are complete.

```sh
git push origin feat/dashboard-ledger
gh pr create --draft --base feat/dashboard-wallets --head feat/dashboard-ledger --title "feat(dashboard): dashboard ledger" --body-file /tmp/feat-dashboard-ledger-pr.md
```

PR body for feat/dashboard-ledger:

## Summary

Implement the dashboard-ledger task for the EXT-9 dashboard. Dependent stack; preserve ledger and seed semantics. Missing backend functionality remains an acceptance blocker.

## Requirements and issue

EXT-9, FR-1 through FR-5, TQ and SE-7. PENDING-HUMAN: Link the EXT-9 tracking issue.

## Verification

Use make check, make fe-e2e, make build, actionlint and strict validators. Observed final local results and environment limitations are recorded above; CI on the exact head remains required.

## Commit help

See the numbered task help file linked from docs/help/README.md.

## AI assistance

Codex drafted the frontend, tests and documentation. Human reviewers own every merged line and must author the vault evidence. No brain files were edited.

## Reviewer checklist

- [ ] I reviewed each change and can explain it in a live walkthrough.
- [ ] Requirement, issue, PR, test, skill and brain links are current, or human follow-ups are explicit.
- [ ] Tests and CI agree with the stated outcome.
- [ ] Money, provider, security and append-only constraints were checked.
- [ ] Human-owned vault evidence and required review are complete.

```sh
git push origin feat/dashboard-panels
gh pr create --draft --base feat/dashboard-ledger --head feat/dashboard-panels --title "feat(dashboard): dashboard panels" --body-file /tmp/feat-dashboard-panels-pr.md
```

PR body for feat/dashboard-panels:

## Summary

Implement the dashboard-panels task for the EXT-9 dashboard. Dependent stack; preserve ledger and seed semantics. Missing backend functionality remains an acceptance blocker.

## Requirements and issue

EXT-9, FR-1 through FR-5, TQ and SE-7. PENDING-HUMAN: Link the EXT-9 tracking issue.

## Verification

Use make check, make fe-e2e, make build, actionlint and strict validators. Observed final local results and environment limitations are recorded above; CI on the exact head remains required.

## Commit help

See the numbered task help file linked from docs/help/README.md.

## AI assistance

Codex drafted the frontend, tests and documentation. Human reviewers own every merged line and must author the vault evidence. No brain files were edited.

## Reviewer checklist

- [ ] I reviewed each change and can explain it in a live walkthrough.
- [ ] Requirement, issue, PR, test, skill and brain links are current, or human follow-ups are explicit.
- [ ] Tests and CI agree with the stated outcome.
- [ ] Money, provider, security and append-only constraints were checked.
- [ ] Human-owned vault evidence and required review are complete.

```sh
git push origin test/dashboard-acceptance
gh pr create --draft --base feat/dashboard-panels --head test/dashboard-acceptance --title "test(dashboard): dashboard acceptance" --body-file /tmp/test-dashboard-acceptance-pr.md
```

PR body for test/dashboard-acceptance:

## Summary

Implement the dashboard-acceptance task for the EXT-9 dashboard. Dependent stack; preserve ledger and seed semantics. Missing backend functionality remains an acceptance blocker.

## Requirements and issue

EXT-9, FR-1 through FR-5, TQ and SE-7. PENDING-HUMAN: Link the EXT-9 tracking issue.

## Verification

Use make check, make fe-e2e, make build, actionlint and strict validators. Observed final local results and environment limitations are recorded above; CI on the exact head remains required.

## Commit help

See the numbered task help file linked from docs/help/README.md.

## AI assistance

Codex drafted the frontend, tests and documentation. Human reviewers own every merged line and must author the vault evidence. No brain files were edited.

## Reviewer checklist

- [ ] I reviewed each change and can explain it in a live walkthrough.
- [ ] Requirement, issue, PR, test, skill and brain links are current, or human follow-ups are explicit.
- [ ] Tests and CI agree with the stated outcome.
- [ ] Money, provider, security and append-only constraints were checked.
- [ ] Human-owned vault evidence and required review are complete.

```sh
git push origin ci/dashboard-pipeline
gh pr create --draft --base test/dashboard-acceptance --head ci/dashboard-pipeline --title "ci(dashboard): dashboard pipeline" --body-file /tmp/ci-dashboard-pipeline-pr.md
```

PR body for ci/dashboard-pipeline:

## Summary

Implement the dashboard-pipeline task for the EXT-9 dashboard. Dependent stack; preserve ledger and seed semantics. Missing backend functionality remains an acceptance blocker.

## Requirements and issue

EXT-9, FR-1 through FR-5, TQ and SE-7. PENDING-HUMAN: Link the EXT-9 tracking issue.

## Verification

Use make check, make fe-e2e, make build, actionlint and strict validators. Observed final local results and environment limitations are recorded above; CI on the exact head remains required.

## Commit help

See the numbered task help file linked from docs/help/README.md.

## AI assistance

Codex drafted the frontend, tests and documentation. Human reviewers own every merged line and must author the vault evidence. No brain files were edited.

## Reviewer checklist

- [ ] I reviewed each change and can explain it in a live walkthrough.
- [ ] Requirement, issue, PR, test, skill and brain links are current, or human follow-ups are explicit.
- [ ] Tests and CI agree with the stated outcome.
- [ ] Money, provider, security and append-only constraints were checked.
- [ ] Human-owned vault evidence and required review are complete.

```sh
git push origin docs/dashboard-guide
gh pr create --draft --base ci/dashboard-pipeline --head docs/dashboard-guide --title "docs(dashboard): dashboard guide" --body-file /tmp/docs-dashboard-guide-pr.md
```

PR body for docs/dashboard-guide:

## Summary

Implement the dashboard-guide task for the EXT-9 dashboard. Dependent stack; preserve ledger and seed semantics. Missing backend functionality remains an acceptance blocker.

## Requirements and issue

EXT-9, FR-1 through FR-5, TQ and SE-7. PENDING-HUMAN: Link the EXT-9 tracking issue.

## Verification

Use make check, make fe-e2e, make build, actionlint and strict validators. Observed final local results and environment limitations are recorded above; CI on the exact head remains required.

## Commit help

See the numbered task help file linked from docs/help/README.md.

## AI assistance

Codex drafted the frontend, tests and documentation. Human reviewers own every merged line and must author the vault evidence. No brain files were edited.

## Reviewer checklist

- [ ] I reviewed each change and can explain it in a live walkthrough.
- [ ] Requirement, issue, PR, test, skill and brain links are current, or human follow-ups are explicit.
- [ ] Tests and CI agree with the stated outcome.
- [ ] Money, provider, security and append-only constraints were checked.
- [ ] Human-owned vault evidence and required review are complete.

## Review links

[#77 · docs/dashboard-ext9](https://github.com/Jdsb06/SELab_project/pull/77), [#78 · chore/dashboard-scaffold](https://github.com/Jdsb06/SELab_project/pull/78), [#79 · feat/dashboard-client](https://github.com/Jdsb06/SELab_project/pull/79), [#80 · feat/dashboard-shell](https://github.com/Jdsb06/SELab_project/pull/80), [#81 · feat/dashboard-wallets](https://github.com/Jdsb06/SELab_project/pull/81), [#82 · feat/dashboard-ledger](https://github.com/Jdsb06/SELab_project/pull/82), [#83 · feat/dashboard-panels](https://github.com/Jdsb06/SELab_project/pull/83), [#84 · test/dashboard-acceptance](https://github.com/Jdsb06/SELab_project/pull/84), [#85 · ci/dashboard-pipeline](https://github.com/Jdsb06/SELab_project/pull/85), [#86 · docs/dashboard-guide](https://github.com/Jdsb06/SELab_project/pull/86)
