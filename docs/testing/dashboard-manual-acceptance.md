# Dashboard acceptance — Dayal Gupta (BT2024167)

4 December 2026 · [EXT-9 #104](https://github.com/Jdsb06/SELab_project/issues/104) · [Traceability #29](https://github.com/Jdsb06/SELab_project/issues/29)

This is an AI-assisted evidence draft for Dayal's review. Codex executed the browser rehearsals below. Dayal's own manual acceptance, comprehension and UI feedback are **pending**; no teammate attendance or approval is inferred from automated results.

## Tested revision and environment

Both completed repetitions used application revision [`0ed8540c7c960ce5279ed7e1617008e45067d17a`](https://github.com/Jdsb06/SELab_project/commit/0ed8540c7c960ce5279ed7e1617008e45067d17a), the observed `main` after Ayush's #101 merge. Only documentation and skill citations changed in this evidence branch. Environment: macOS 27.0.1 arm64, Python 3.12.5, SQLite 3.45.3, Node 24.4.1, Playwright 1.65.1, headless Chromium 159.0.8154.6. Generated disposable credentials stayed in process/browser memory and are omitted.

## Two observed browser rehearsals

```sh
make setup
make fe-setup
make fe-build
cd frontend
npx playwright test --project=chromium --repeat-each=2 --workers=1
```

Observed: **12 passed in 15.5 seconds** — six browser cases, twice. [Checked-in browser suite](../../frontend/e2e/dashboard.spec.ts) starts a loopback [test-only server](../../tests/e2e/dashboard_server.py) with temporary storage. Both repetitions share that server, use new browser contexts and create new financial fixtures. The server's seed/corruption/merchant/delivery fixtures are test helpers, not production endpoints. The injected webhook transport returns 202 without contacting a real HTTPS receiver.

Codex additionally ran a temporary supplemental Playwright harness **twice, each with its own fresh temporary database and production Uvicorn app** on loopback port 8012. It initialized the database, provisioned a merchant using `app.merchant_cli`, created a wallet through the browser and seeded it with the actual `app.cli seed` command under `LEDGER_ENV=demo` / `ALLOW_SEEDING=true`. All merchant extensions and dashboard were enabled; fees were explicitly zero. It then followed the payment/payout/history UI steps below, cleared credentials and restarted the same ledger with dashboard and merchant extensions disabled. The temporary harness is not added as release tooling; the actions and observed values below allow a reviewer to repeat the checks using the [demo script](../demo-script.md) and [guide](../user-guide-dashboard.md).

Two preliminary supplemental attempts stopped because the harness incorrectly expected capture/refund to return intent status and displayed amounts to be JSON numbers. The documented endpoints return transactions and the dashboard preserves integers as strings. After correcting those harness assertions, both complete repetitions below passed; no application change was made.

| Case | Rehearsal 1 | Rehearsal 2 | Actual outcome and evidence |
| --- | --- | --- | --- |
| Browser wallet creation and terminal funding | Pass | Pass | Wallet started at zero; actual seed CLI posted 1000 paise; browser displayed INR 10.00. Supplemental production-app run. |
| Transfer exact replay and changed payload | Pass | Pass | Same-key retry showed the same transaction; changed amount showed the key-conflict alert. Checked-in real-backend browser case. |
| Competing debits | Pass | Pass | After 200- and 300-paise transfers, two 300-paise requests yielded one committed and one rejected result. Checked-in browser case. |
| Lookup, reversal, second reversal | Pass | Pass | Original transaction was inspected, reversal returned linked history, and another reversal attempt showed already-reversed rejection. Checked-in browser case. |
| Clean reconciliation | Pass | Pass | Supplemental ledger had four transactions: seed 1000, capture 600, refund 100, payout 125. Debits and credits both 1825 paise; status `ok`. |
| Corrupt reconciliation and errors | Pass | Pass | Disposable corruption rendered FAIL and no PASS. Missing key, 429/Retry-After and injected 500 rendered errors and no PASS. Checked-in browser cases. |
| Payment authorization/capture/refund/cancel | Pass | Pass | 600-paise intent became AUTHORIZED, then inspection showed CAPTURED; refund of 100 produced PARTIALLY_REFUNDED. A separate 100-paise authorization was cancelled. Supplemental run; fee/hold-expiry boundaries remain integration-test evidence. |
| Payout and retry | Pass | Pass | 125-paise payout returned SETTLED; retry returned the identical payout. Supplemental and checked-in cases. |
| Statement filters and running balance | Pass | Pass | PAYOUT plus current UTC date filters showed INR -1.25 and running balance INR 3.75 (375 paise after capture/refund/payout). An empty 2000-01-01 range showed no transactions. Supplemental run. |
| Webhook inspection/replay with injected receiver | Pass | Pass | Checked-in case showed DELIVERED, inspected it, then replay showed PENDING. This tests the local injected transport. |
| Actual approved HTTPS receiver delivery/inspection/replay | Blocked | Blocked | No approved HTTPS receiver/configuration supplied. Do not count the injected transport as real-network evidence. |
| Theme, narrow navigation, accessibility | Pass | Pass | Dark surfaces and 360px navigation regressions passed. Seven pages had zero serious/critical axe violations in the checked-in case. Full human keyboard/visual assessment remains pending. |
| Clear credentials and stale-result safety | Pass | Pass | Both credential fields cleared; next reconciliation showed an auth error and removed PASS. Local/session storage were empty. Supplemental run. |
| Dashboard/extension disabled | Pass | Pass | Restarted with `EXT_DASHBOARD=false` and `LEDGER_EXTENSIONS=''`: `/app` returned 404, new core wallet returned 201, historical reconciliation remained `ok`. Supplemental run. |
| Dayal's personal walkthrough and comprehension | Blocked | Blocked | Dayal must supply his own observations and sign-off after reviewing this draft. |

## Existing evidence and remaining acceptance

Earlier technical evidence is linked rather than relabelled as a personal rehearsal: [dashboard browser PR #84](https://github.com/Jdsb06/SELab_project/pull/84), [integration/closeout #87](https://github.com/Jdsb06/SELab_project/pull/87), [accessibility follow-up #100](https://github.com/Jdsb06/SELab_project/pull/100), [historical dashboard report](../reports/day-6-dashboard-r10.md), and [Days 1–6 closeout](../reports/days-1-6-closeout.md). Those reports contain their own tested revisions and CI links. The new repetitions above establish results only for the stated application revision/environment, not hosted CI for the new evidence commit.

PENDING-HUMAN: Dayal records his actual browser, tested revision, per-case outcomes, UI feedback and explanation of the replay/hold/refund/reversal behavior. An independent teammate reviews the report and related Brain drafts. Real HTTPS webhook acceptance remains blocked until an approved receiver is provided. Keep #104 open while those items remain outstanding.

Related: [ADR 0013](../adr/0013-dashboard-stack.md), [feature-switch/CSP tests](../../tests/integration/test_dashboard.py), [traceability](../traceability.md), [Dayal's AI-session draft](../../brain/projects/dayal-evidence-ai-session.md).
