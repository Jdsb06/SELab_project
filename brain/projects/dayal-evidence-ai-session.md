---
title: Dayal Brain and Dashboard Evidence Session
type: ai-session
created: 2026-12-04
requirements: [FR-5, EXT-9, SK-3, SE-3, SE-5, SB-2, SB-3, SB-5, SB-6]
sources:
  - "../../docs/ai-policy.md"
  - "../../docs/testing/dashboard-manual-acceptance.md"
  - "../../docs/reports/dayal-evidence-2026-12-04.md"
  - "../../docs/adr/0011-merchant-authorization.md"
  - "../../docs/adr/0013-dashboard-stack.md"
  - "../../docs/design/merchant-prerequisites.md"
  - "../../frontend/src/App.tsx"
  - "../../frontend/src/api.ts"
  - "../../frontend/src/money.ts"
  - "https://github.com/Jdsb06/SELab_project/pull/101#pullrequestreview-6193174987"
  - "https://github.com/Jdsb06/SELab_project/pull/102#pullrequestreview-6192900524"
---

# Dayal Brain and Dashboard Evidence Session

**Dayal Gupta (BT2024167) — AI-assisted draft for author confirmation and independent peer review.**

## Goal and attribution

Dayal requested drafts of his reconciliation and PARA notes, updates to the index/log and supported ADR citations, dashboard evidence, and a check of Kanav's follow-up. He reports having reviewed the existing Brain resources. That statement does not establish review of the new drafts created in this session.

Codex inspected the frozen SRS and amendment, source files and tests, existing notes, current GitHub issues and PR approvals. Dayal explicitly authorized documentation drafting without the unavailable `Project_2_Financial_Ledger.pdf` and `SDLC_and_Workflow.pdf`, using the SRS, amendment and supplied Days 1–6 completion plan. This is a limited source-document waiver for these drafts; neither original PDF is represented as read.

## What Codex drafted and ran

Codex drafted [[resources/reconciliation]] and [[resources/para-evidence-conventions]], added navigation, updated relevant ADR/skill backlinks and prepared the dated log/report. Codex ran the ingest preflights, validators, cited regression tests and disposable-ledger browser checks. [Dashboard report](../../docs/testing/dashboard-manual-acceptance.md) records their scope and limits. These are Codex-executed results, not commands Dayal personally ran.

GitHub already records Dayal's approval of [Ayush's PR #101](https://github.com/Jdsb06/SELab_project/pull/101#pullrequestreview-6193174987) at `9ad7764799b921cbaa1b8717f7c3470fb02ba52b` and [Kanav's PR #102](https://github.com/Jdsb06/SELab_project/pull/102#pullrequestreview-6192900524) at `ed3ffa73fe25d15e017afea2c09bf7f3784f78a9`. Both PRs merged. The latter report tests `105cec465606f8142507d1efbf78a809b756c742`; its approval is not evidence that Kanav's pending human-led session occurred.

## Merchant and dashboard decisions checked against sources

[ADR 0011](../../docs/adr/0011-merchant-authorization.md) uses persisted authorization holds rather than moving money during confirmation: capture posts the ledger transaction, while unexpired holds protect available funds across writers/restarts. Refunds append linked postings. Integer fees round down and remain retained on refund, so gross refund availability must be checked. The [prerequisite contract](../../docs/design/merchant-prerequisites.md) and [payment regressions](../../tests/integration/test_payments.py) are the primary evidence. The browser rehearsal uses zero configured fees; it cannot establish retained-fee or expiry boundary coverage. A separate distilled merchant note and Dayal's own explanation remain required.

[ADR 0013](../../docs/adr/0013-dashboard-stack.md) serves built React assets from the API to keep one application origin/image. [App.tsx](../../frontend/src/App.tsx) holds admin/merchant credentials in React state and offers clear/reload behavior. [api.ts](../../frontend/src/api.ts) preserves response integers losslessly; [money.ts](../../frontend/src/money.ts) parses display input with BigInt and rejects unsafe serialized amounts. This keeps financial effects in the documented backend. [Feature-switch tests](../../tests/integration/test_dashboard.py) check disabled `/app` and CSP; [browser tests](../../frontend/e2e/dashboard.spec.ts) check observable correctness and accessibility. Passing those tests does not establish every WCAG criterion or independent human comprehension.

## What worked, what failed, and what remains

The focused reconciliation/Brain suite passed 25 tests. Two repeated Chromium suites passed 12 checks. The supplemental harness initially expected capture/refund responses to contain intent status and expected displayed amounts to be JSON numbers. Source inspection showed transaction responses and lossless string values were correct; Codex corrected the temporary harness, without changing application behavior. The dashboard report records the subsequent completed runs.

The first setup/GitHub attempts were blocked by the network sandbox; rerunning authorized operations outside it restored access. No credential is included in this evidence. No approved HTTPS receiver was supplied, so real-network webhook acceptance stays blocked even though the injected-receiver browser test passes.

Dayal still needs to read/edit these drafts, record his own manual acceptance, comprehension and UI feedback, and confirm the final log entry. Kanav owns the human-led Stage 4 session, review note and rollback/reversal research. Ayush owns Stage 1 reflection and the final release process. Independent peer approval is required before treating this draft as team-approved evidence. [Dated handoff and citation gaps](../../docs/reports/dayal-evidence-2026-12-04.md) · [[log]]
