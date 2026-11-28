# Dashboard live demo

Follow [setup and annotated screenshots](user-guide-dashboard.md). Create two
wallets in the browser. In the configured terminal, seed the source using the
shown disposable CLI command. Inspect its balance from the browser.

Transfer 200 of 1000 seeded minor units, retry its original key, then reuse the
key with changed amount and explain the rejection. Make a separate 300-unit
transfer, leaving 500, then race two 300-unit transfers: one commits and one
fails. Explain each generated key and inspect the resulting transaction IDs.

Look up the first committed transfer in Ledger. Reverse it after confirming,
inspect the original/reversal links, then attempt another reversal and explain
the rejection. Enter the admin credential and run reconciliation. Explain that
an error response cannot be represented as PASS. Demonstrate the payment
lifecycle with a locally provisioned merchant, including holds and refunds.

In Ledger, load the wallet history with the admin credential. Switch to a
merchant statement, filter by payout or date, and show the signed change and
running balance. In Payouts, request simulated settlement, retry the same
operation and inspect the settled transaction.

With the configured HTTPS receiver and outbox worker, open Webhooks and load
the merchant's deliveries. Inspect one attempt, replay its terminal delivery
and verify the new cycle keeps the same event ID. The browser automation uses
an injected receiver to exercise the flow locally under the outbound policy.

Use the theme and keyboard navigation, clear credentials, then restart with
`EXT_DASHBOARD=false`. Verify that `/app` returns 404 and core wallet operations
and reconciliation remain available.

PENDING-HUMAN: Rehearse the demo and record every member's comprehension,
UI feedback and the significant AI-session review in human-authored notes.
