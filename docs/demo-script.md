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

Identify unavailable history/statements, payout settlement and delivery/replay
APIs honestly; their acceptance remains pending. Show theme and keyboard
navigation, clear credentials, then restart with EXT_DASHBOARD=false and prove
/app is 404 while wallet operations and reconciliation still work.

PENDING-HUMAN: Rehearse the demo and record every member's comprehension,
UI feedback and the significant AI-session review in human-authored notes.
