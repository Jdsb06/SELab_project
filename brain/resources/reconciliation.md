---
title: Reconciliation and Balance Drift
type: research
created: 2026-12-04
requirements: [FR-5, NFR-3, TQ-3, SB-3]
sources:
  - "../../docs/srs/Financial_Ledger_SRS_2.pdf, §§3.3 and 4.5 (v1.1)"
  - "../../app/application/reconciliation.py"
  - "../../app/providers/interfaces.py"
  - "../../app/providers/sqlite/ledger.py"
  - "../../scripts/reconcile_cli.py"
  - "../../tests/integration/test_reconciliation.py"
  - "../../tests/integration/test_reconciliation_properties.py"
  - "../../docs/adr/0002-sqlite-wal.md"
---

# Reconciliation and Balance Drift

**Prepared for Dayal Gupta (BT2024167). AI-assisted draft for his review; independent peer review pending.**

## Research question

How can an administrator tell whether committed postings and recorded balances agree, and what distinguishes a discrepancy from a scan that could not finish?

## What the check verifies

FR-5 requires a consistent committed snapshot. `reconcile(provider)` obtains accounts, transaction currencies and postings through `LedgerProvider.read()`. The SQLite adapter owns the read transaction; the reconciliation service does not open a SQLite connection itself. Reading all three collections from one snapshot avoids comparing balances from one moment with entries from another. [Implementation](../../app/application/reconciliation.py) · [Provider and snapshot contracts](../../app/providers/interfaces.py) · [SQLite adapter](../../app/providers/sqlite/ledger.py)

For each transaction and currency, the service compares total debits with total credits. For every account it independently computes credits minus debits and compares that number with the stored balance. This includes the system funding account, so a balanced user-wallet display alone cannot establish a clean ledger. A wallet with no postings must compare against zero. The check also reports missing transaction entries and postings whose account or transaction currency/reference disagrees. INR and USD totals stay separate; the scan performs no FX. [SRS §4.5](../../docs/srs/Financial_Ledger_SRS_2.pdf) · [Scan and discrepancy types](../../app/application/reconciliation.py)

## How drift is reported

The authenticated `GET /v1/admin/reconciliation` returns per-currency `debit_totals` and `credit_totals`, `wallet_comparisons`, counts, and `mismatches`. A completed clean scan has `status: "ok"`; a completed inconsistent scan has `status: "mismatch"`. Both can return HTTP 200: the report body carries the accounting result. Each discrepancy identifies its `code`, currency, affected wallet/account or transaction ID, and `expected_minor` / `actual_minor`. For a balance discrepancy, expected means the posting sum and actual means the recorded balance. For `unbalanced_transaction`, those fields contain debit and credit totals respectively. The report does not repair either value. [Report calculation](../../app/application/reconciliation.py) · [API regressions](../../tests/integration/test_reconciliation.py)

For example, the discrepancy regression seeds 100 paise, changes the stored wallet balance to 101, and inserts an extra 5-paise credit. Reconciliation reports a ledger balance of 105 against the stored 101, an unbalanced transaction and a transaction with missing entries. A second read gives the same report and the stored balance stays 101. These changes are deliberate disposable-test corruption, not a funding or repair procedure.

A failed scan is a separate error: the API returns a redacted HTTP 500 `reconciliation_failed`, rather than an empty clean report. Missing or incorrect administrator credentials return 401. The local CLI prints the report and exits 0 for clean, 1 for discrepancies, or 2 if it cannot scan. A missing database is not created as a side effect. [CLI](../../scripts/reconcile_cli.py) · [Error decision](../../docs/adr/0008-error-model.md)

## Balanced and mismatched test evidence

All test names below are in [the reconciliation integration suite](../../tests/integration/test_reconciliation.py), except the final property test.

| Case | Regression | What its assertions establish |
| --- | --- | --- |
| Empty and protected | `test_empty_reconciliation_and_credentials` | Empty committed history is clean; missing/wrong credentials are rejected. |
| Seed, transfer, reversal, empty wallet | `test_reconcile_seed_transfer_reversal_and_empty_wallet` | Three transactions total 1500 INR minor units on each side; wallet balances are 1000, 0 and 0, including an empty USD wallet. |
| Wallet and posting drift | `test_reconciliation_reports_mismatches_without_repair` | Stored 101 versus posted 105 produces `wallet_balance_mismatch`, `unbalanced_transaction` and `missing_entries`; no silent repair. |
| Funding-account drift | `test_scan_detects_drift_in_the_funding_account` | Wallet comparisons can all match while funding expected -105 versus actual -100 makes the overall report fail; CLI exits 1 and leaves corruption unchanged. |
| Incomplete scan | `test_failed_scan_returns_redacted_problem` | Missing entries table produces a redacted error, never a false pass. |
| Generated operations | `test_reconciliation_matches_model_and_detects_balance_drift` | A generated model balances before a one-paise mutation and detects the affected wallet afterwards. [Property test](../../tests/integration/test_reconciliation_properties.py) |

These are executable checks, not proof of a human walkthrough. The dated command results belong in [[log]]; the dashboard acceptance report distinguishes browser automation from Dayal's manual acceptance.

## Requirement-to-test example

[FR-5 / issue #5](https://github.com/Jdsb06/SELab_project/issues/5) → this note → [ADR 0002, consistent read snapshot](../../docs/adr/0002-sqlite-wal.md) → [reconciliation service](../../app/application/reconciliation.py) → `test_reconciliation_reports_mismatches_without_repair` → [core closeout PR #64](https://github.com/Jdsb06/SELab_project/pull/64). [simulate-transfer](../../skills/simulate-transfer/SKILL.md) also checks clean reconciliation after its real transfer workflow. [[resources/para-evidence-conventions]] explains how to preserve the tested revision and run evidence alongside this chain.
