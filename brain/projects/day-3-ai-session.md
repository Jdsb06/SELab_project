---
title: Day 3 AI Session
type: ai-session
created: 2026-11-24
requirements: [SB-2, SB-5, SB-6, TQ-7]
sources:
  - "Jdsb06's Day 3 terminal transcript and teach-back, 2026-11-24"
  - "docs/reports/day-3-r10.md"
  - "docs/testing/stage-3-results.md"
  - "https://github.com/Jdsb06/SELab_project/pull/64"
  - "https://github.com/Jdsb06/SELab_project/actions/runs/45455439742"
---

# Day 3 AI Session

I used Codex to finish the Day 3 ledger work and help me understand the results. I supplied the terminal output and explained the transfer, Docker fix, and Day 4 demo in my own words. Codex organized my answers into this note and [[projects/stage-3-review]].

## What Codex did

Codex implemented the remaining transaction lookup, reversals, and reconciliation work. It fixed the Docker database path, added the live transfer simulation and regression tests, and wrote the testing and handoff documents. I also asked Codex to run some other commands and report their output. The project results record those checks. [Day 3 closeout PR](https://github.com/Jdsb06/SELab_project/pull/64) · [Stage 3 results](../../docs/testing/stage-3-results.md)

## What I ran and saw

I switched to the `feat/jdsb06-day3-completion` checkout and ran these two commands using its virtual environment:

```sh
.venv/bin/python skills/simulate-transfer/scripts/run.py
.venv/bin/python skills/local-check/scripts/run.py
```

The simulation created two empty INR wallets and seeded the sender with 1,000 paise. The first transfer left 800 and 200 paise. Replaying it returned an identical response with one financial effect. Two concurrent transfers then left 550 and 450 paise. Reconciliation reported four transactions and 1,450 paise on each side.

The local check built the wheel, ran 184 tests successfully in 6.77 seconds, started the server, and fetched a successful reconciliation of the empty ledger. Pytest reported one Starlette TestClient deprecation warning about `httpx`. My earlier vault skill commands were run from the Stage 2 checkout and are recorded separately in [[log]].

## What I understood about retrying a transfer

The service grabs the SQLite write lock before checking balances or claiming the key. It commits the ledger entries and saved response in one transaction. If the first transfer committed and the client lost the response, using the same key and payload returns the saved response without moving money again. Using that key with a different payload returns `409`. If the first request fails before commit, the key claim and the ledger changes roll back together so the client can retry. [ADR 0004 — Persistent idempotency](../../docs/adr/0004-idempotency.md) · [[resources/sqlite-concurrency]]

## What I learned from the Docker failure

The container runs as a non-root user. It tried to create its database under the application directory, where that user lacked write permission. The fix set the path to `/var/lib/ledger/ledger.sqlite` and gave the container user ownership of the data directory. I learned why the hosted smoke check creates and reads a wallet after startup: that also exercises SQLite from inside the container. [Hosted smoke verification](https://github.com/Jdsb06/SELab_project/actions/runs/45455439742)
