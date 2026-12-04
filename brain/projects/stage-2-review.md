---
title: Stage 2 Design Review
type: stage-review
created: 2026-11-24
requirements: [FR-1, FR-2, FR-3, FR-4, FR-5, SE-2, SE-3, SE-4, SB-2, SB-5]
sources:
  - "docs/design/architecture.md"
  - "docs/design/data-model.md"
  - "docs/design/dev-plan.md"
  - "docs/api/contract.md"
  - "docs/testing/stage-2-results.md"
  - "docs/reports/day-2-r10.md"
  - "https://github.com/Jdsb06/SELab_project/blob/main/docs/srs/Financial_Ledger_SRS_2.pdf"
  - "https://github.com/Jdsb06/SELab_project/blob/main/docs/srs/SRS-1.2-amendment.md"
  - "https://github.com/Jdsb06/SELab_project/commit/a6525cda3b10a89eed62feed2993139e9d58919b"
---

# Stage 2 Design Review

Codex helped draft this walkthrough of Dayal Gupta’s design for Jashandeep Singh Bedi (`Jdsb06`). Human sign-off and independent PR review are pending. The assistance and terminal evidence are recorded in [[projects/day-2-ai-session]] and [[log]].

## Goal of Stage 2

The goal of Dayal’s Stage 2 design was to work out how the ledger should be built before Day 3 implemented the financial workflows. The output was an API contract, a database schema, provider interfaces, design decisions, and a test plan. I’d judge this stage by whether a teammate can follow those decisions into implementation and test them.

## Architecture and design files reviewed

- The architecture shows how a FastAPI request reaches the service, applies the ledger rules, and uses a provider to persist the result. The transfer sequence lets me trace a request from the balance check to commit and see what happens on a retry. [Architecture](../../docs/design/architecture.md)
- The data model shows how users own wallets and how transactions group their debit and credit entries. Reading those rules alongside the migration makes it clear which ones SQLite can enforce by itself. [Data model](../../docs/design/data-model.md) · [Initial SQL migration](../../app/providers/sqlite/migrations/0001_initial.sql)
- The contract and plans show which routes Day 3 must implement and which tests should prove each requirement. [API contract](../../docs/api/contract.md) · [Development plan](../../docs/design/dev-plan.md) · [Test plan](../../docs/testing/test-plan.md)

## Important decisions I understood

- **Put the balance check inside the write transaction.** With WAL, SQLite readers can continue while there’s one writer. `BEGIN IMMEDIATE` gets the write transaction before reading the wallet balance. From there the service uses one connection for the key claim, entries, balances, and saved result, then commits once. [[resources/sqlite-concurrency]]
- **Keep money as integers and preserve the audit trail.** Store paise or cents and check signed 64-bit arithmetic in the service. SQLite constraints and triggers protect individual rows, and the service checks that the debit and credit totals match across rows. A reversal adds a linked transaction with opposite entries and can happen once. [Data model](../../docs/design/data-model.md)
- **Make retry and reconciliation behaviour explicit.** A matching key and payload replay the stored result, even after restart. A changed payload conflicts. Reconciliation reads one consistent snapshot and compares every wallet, including empty ones, against the entries. A failed scan returns an error. [ADR 0004 — Persistent idempotency](../../docs/adr/0004-idempotency.md) · [Architecture](../../docs/design/architecture.md)

## What worked

Dayal’s design gives me a concrete path to follow for a transfer, a retry, and a reversal. The migration puts nonnegative wallet balances, entry currency consistency, and history immutability into executable checks. Stage 2 testing caught a real gap where `INSERT OR REPLACE` could bypass the delete triggers. The insert guards and regression tests now cover that case. [Stage 2 verification report](../../docs/testing/stage-2-results.md)

## What failed or is still pending

- The Stage 2 report recorded strict brain and skill validation failures at handoff. The initial Ubuntu run found four pending skill citations. Both strict validators passed after citations were added. Human review of the evidence is pending. [Stage 2 verification report](../../docs/testing/stage-2-results.md)
- Financial routes still return 501, and reconciliation still returns an empty `design-stub` response. Service-level rollback, concurrency, persistence and reconciliation tests are Day 3 work. [Architecture](../../docs/design/architecture.md) · [Test plan](../../docs/testing/test-plan.md)
- The proposed extension contract needs to be aligned with the v1.2 amendment. Human sign-off and hosted CI evidence for this design commit are still open in the available records. [Day 2 R10 report](../../docs/reports/day-2-r10.md)

## Results of local verification

| Evidence | Observed result |
| --- | --- |
| Day 2 Stage 2 report, 23 November | `make check` passed with 122 tests and 94.21% coverage. The report also records OpenAPI parity, migration and SQL tests, a successful wheel, all four `local-check` steps, and six rendered diagrams. |
| Codex rerun, 24 November, Linux, Python 3.12.13, SQLite 3.51.2 | `python -m pytest -p no:cacheprovider -q tests/providers/test_sqlite.py` passed all 68 provider tests. |
| Codex vault checks, 24 November, Python 3.12.13 | `python -m tools.validate_brain --strict` exited 0. `python -m tools.validate_skills --strict` exited 1 and listed four pending citations. |

The Ubuntu rerun also recorded 122 passing tests and 94.21% coverage. My own terminal transcript records the strict brain command and the three brain skill runs. The earlier full-suite numbers come from the team report. [Stage 2 verification report](../../docs/testing/stage-2-results.md) · [[log]]

## Human reviewers and evidence

Dayal Gupta (`DayalGupta03`) is the author of the Stage 2 design commit. I’m Jashandeep Singh Bedi (`Jdsb06`), and my terminal transcript is the evidence for the vault and skill commands I ran. Dayal led Day 2. I own the Stage 2 evidence work package, with Ayush Patel (`Ayush-patel9`) requested as its independent reviewer. The available records do not identify a completed independent reviewer, approval URL, or hosted CI run for the design commit. [Design commit](https://github.com/Jdsb06/SELab_project/commit/a6525cda3b10a89eed62feed2993139e9d58919b) · [Day 2 R10 report](../../docs/reports/day-2-r10.md)

## Final SRS v1.1 and optional extension scope

The v1.1 SRS defines the core release requirements. FR-1 covers wallet creation and retrieval with ledger-backed funding for demos. FR-2 covers idempotent transfers, FR-3 concurrent wallet writes, FR-4 immutable history and linked reversals, and FR-5 admin reconciliation. [Final SRS v1.1, §§3.3 and 4](https://github.com/Jdsb06/SELab_project/blob/main/docs/srs/Financial_Ledger_SRS_2.pdf)

The merchant features belong to the additive v1.2 amendment and are disabled by default. Before implementing them, match the proposed Stage 2 endpoints to the amendment’s EXT-1 through EXT-8. The gaps include local key provisioning, authorization holds and expiry, fees posted with capture, payout status, merchant statements, and rate limits. Core tests should pass with the extension disabled. [SRS v1.2 amendment](https://github.com/Jdsb06/SELab_project/blob/main/docs/srs/SRS-1.2-amendment.md)

## What Day 3 should implement

1. Implement wallet creation and reads, checked integer posting, and a shared write transaction for transfers and persistent idempotency.
2. Add the disposable-demo seed CLI and linked reversals. Exercise duplicate seeds, reversal races, and insufficient funds after a seed has been partly spent.
3. Replace the reconciliation stub with a read-snapshot scan that reports mismatches and returns an error when the scan fails.
4. Run the FR-1 through FR-5 workflows end to end. Use a file-backed WAL database for competing debits, concurrent credits, and mixed transfers. Inject failures mid-write to check rollback and reopen the database to check replay after restart. [Development plan](../../docs/design/dev-plan.md) · [Test plan](../../docs/testing/test-plan.md)

## 4 December evidence follow-up — Dayal draft

[[resources/reconciliation]] now explains the implemented committed-snapshot scan and its balanced, drift and failed-scan regressions. [[resources/para-evidence-conventions]] explains how to preserve the requirement/issue/ADR/code/test/run trail. Both are AI-assisted drafts prepared for Dayal Gupta (BT2024167), awaiting his confirmation and independent peer review. This addition preserves the original Stage 2 observations above rather than rewriting historical stub behavior as a current result. [Current citation gaps and suggested owners](../../docs/reports/dayal-evidence-2026-12-04.md#human-tasks-and-unresolved-citations)
