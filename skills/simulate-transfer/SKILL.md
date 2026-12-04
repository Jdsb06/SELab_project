---
name: simulate-transfer
description: Demonstrate wallet creation, demo funding, exact replay and concurrent transfers against a disposable local ledger.
metadata:
  version: "1.1"
---

# simulate-transfer

Trigger: Verify the Day 3 transfer workflow on a disposable local ledger.

1. Run scripts/run.py with the repository Python 3.12 environment.
2. Verify the two INR wallets start at zero and the CLI seeds 1000 minor units.
3. Read the keyed transfer and replay results, then check both concurrent transfers.
4. Verify the final balances and full admin reconciliation report. Record the observed run in the Stage 3 evidence and the human-owned log.

Expected output: A PASS line for each step, final balances of 550 and 450, and reconciled debits and credits of 1450 minor units each.

Pass/fail: Any failed step or invariant returns nonzero. The runner uses a temporary database and stops its loopback server.

Brain citation: [[resources/sqlite-concurrency]]

Reconciliation interpretation: [[resources/reconciliation#Balanced and mismatched test evidence]] explains the clean report this skill expects and the separate discrepancy regressions. The new note is a Dayal review draft.

Use [the launcher](scripts/run.py) and the [expected cases](evals/cases.yaml).

For the additive merchant workflow, pass `--stripe-simulated`. This uses only
the local simulated ledger to verify authorization, capture replay, fee, refund,
payout and reconciliation. It requires no external payment credentials.
