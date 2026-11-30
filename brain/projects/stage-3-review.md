---
title: Stage 3 Review
type: stage-review
created: 2026-11-24
requirements: [FR-1, FR-2, FR-3, FR-4, FR-5, SB-2, TQ-3, TQ-7, TQ-8]
sources:
  - "Jdsb06's Day 3 terminal transcript and teach-back, 2026-11-24"
  - "docs/testing/stage-3-results.md"
  - "docs/testing/defect-log.md"
  - "docs/reports/day-3-r10.md"
  - "https://github.com/Jdsb06/SELab_project/pull/64"
  - "https://github.com/Jdsb06/SELab_project/pull/64#pullrequestreview-6045140626"
  - "https://github.com/Jdsb06/SELab_project/actions/runs/45450945343"
  - "https://github.com/Jdsb06/SELab_project/actions/runs/45455439742"
  - "https://github.com/Jdsb06/SELab_project/issues/59"
---

# Stage 3 Review

I ran the transfer simulation and the local check, and used the recorded test and CI evidence to review the rest of the Day 3 core. Codex organized my explanation and terminal output into this note. [[projects/day-3-ai-session]] · [[log]]

## What worked

| Requirement | What the evidence showed |
| --- | --- |
| FR-1 — Wallets and opening funding | In my simulation, both INR wallets started at zero. Seeding put 1,000 paise in the sender's wallet. |
| FR-2 — Transfer and replay | In my simulation, a transfer moved 200 paise. Replaying it returned the same response and left balances at 800 and 200 paise. |
| FR-3 — Concurrent updates | In my simulation, two concurrent transfers brought the balances to 550 and 450 paise. The recorded WAL workloads also show five affordable debits out of eight attempts and one financial effect for concurrent requests with the same key. |
| FR-4 — Immutable history and reversal | The recorded walkthrough looked up the original transfer, appended one linked reversal, and kept the original transaction in history. The regression tests show that a reversal fails if the wallet cannot cover it. |
| FR-5 — Reconciliation | My simulation reconciled four transactions with 1,450 paise on each side. The recorded regressions show that reconciliation reads a consistent snapshot, compares stored wallet balances with ledger-derived balances, and reports drift. |

My `local-check` run built the wheel, passed 184 tests with one Starlette TestClient deprecation warning, started the server, and reconciled an empty ledger. The full FR-1 through FR-5 walkthrough and the WAL workloads are recorded in the project evidence. [Stage 3 results](../../docs/testing/stage-3-results.md) · [Measured WAL workloads](../../docs/testing/results/concurrency-day3-closeout-2026-11-24.md)

## What failed and how it was fixed

The first post-merge Docker smoke run failed during startup because the non-root app tried to create a SQLite database in a directory it could not write to. The fix configured `/var/lib/ledger/ledger.sqlite` and made its parent directory writable by the container user. In the later hosted run, the app started, created a wallet, and read the same wallet back. For future changes that require storage at startup, I would keep that write-and-read step in the image smoke test. [Defect #63](https://github.com/Jdsb06/SELab_project/issues/63) · [Failed run](https://github.com/Jdsb06/SELab_project/actions/runs/45450945343) · [Successful hosted run](https://github.com/Jdsb06/SELab_project/actions/runs/45455439742)

## Day 4 handoff to Kanav

Start from a fresh demo database. Create two wallets, seed the sender, transfer once, replay it, look up the original transaction, reverse it, and reconcile. Use the lookup to show that the original remains in history and that one linked correction posts the opposite entries. Explain why the reversal is rejected when the wallet has insufficient funds. Finish by showing that reconciliation compares debits and credits and checks each wallet against its entries using one snapshot.

In the recorded curl walkthrough, the reversal restored balances to 1,000 and 0 paise. The separate simulation runs two more transfers and finishes at 550 and 450 paise. Use the matching result for the workflow being demonstrated. [Day 4 walkthrough issue](https://github.com/Jdsb06/SELab_project/issues/59) · [Demo commands](../../README.md)

## Review evidence

Kanav (`KINGKK-007`) approved Day 3 closeout PR #64 on 24 November 2026 at head `755b594`. GitHub records `767c90e` as the merge commit. The later successful hosted smoke run recorded above used `6a85333`. [Independent approval](https://github.com/Jdsb06/SELab_project/pull/64#pullrequestreview-6045140626) · [Day 3 closeout PR](https://github.com/Jdsb06/SELab_project/pull/64) · [Hosted smoke run](https://github.com/Jdsb06/SELab_project/actions/runs/45455439742)
