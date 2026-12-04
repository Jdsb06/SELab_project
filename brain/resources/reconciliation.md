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

**Dayal Gupta (BT2024167) — AI-assisted draft for review. Independent peer review pending.**

## Research question

How do we know that the money recorded in the wallet is the same as the money shown by its ledger entries? Also, what should happen if the check finds a difference or cannot finish?

## What the check verifies

My understanding of reconciliation is that it checks whether our recorded balances agree with the history behind them. It is not enough to look at the current wallet balance only. We also need to calculate that balance again from the entries. This is what FR-5 asks for. [SRS §4.5](../../docs/srs/Financial_Ledger_SRS_2.pdf)

`reconcile(provider)` reads accounts, transaction currencies and postings using `LedgerProvider.read()`. They all come from one committed snapshot. Otherwise, a transfer could happen between two reads and we might compare an old balance with newer entries. The SQLite adapter handles this read transaction, so the reconciliation service does not open SQLite connections itself. [Implementation](../../app/application/reconciliation.py) · [Provider contract](../../app/providers/interfaces.py) · [SQLite adapter](../../app/providers/sqlite/ledger.py)

There are two main checks here:

- For each transaction and currency, total debits should equal total credits.
- For each account, credits minus debits should equal its stored balance.

The system funding account is included also. So even if every user wallet matches, the full report can still fail because the funding account has a difference. A wallet with no entries should have a zero balance. The scan also checks for missing entries and postings with a wrong account or transaction reference/currency. INR and USD are checked separately; there is no currency conversion. [Scan code](../../app/application/reconciliation.py)

## How drift is reported

The admin calls `GET /v1/admin/reconciliation`. The response contains `debit_totals`, `credit_totals`, `wallet_comparisons`, counts and `mismatches`. If the scan finishes and everything agrees, its status is `ok`. If it finishes but finds a difference, the status is `mismatch`. Both reports can have HTTP 200, so we need to read the report status also. HTTP 200 alone does not mean the ledger passed. [Report fields](../../app/application/reconciliation.py) · [API tests](../../tests/integration/test_reconciliation.py)

Each mismatch gives a code, currency, affected account/wallet or transaction ID, and `expected_minor` / `actual_minor`. For a balance mismatch, expected is the value calculated from postings and actual is the stored balance. For an `unbalanced_transaction`, these fields show the debit and credit totals. The scan reports the problem without changing the values.

The mismatch test gives a useful example. It seeds 100 paise, changes the stored wallet balance to 101 and adds an extra credit of 5. Now the entries give 105, but the stored balance says 101. The report shows that difference, the unbalanced transaction and another transaction with missing entries. Reading the report again still gives the same result, and the balance stays 101. This corruption is only made in a disposable test database. [Mismatch regression](../../tests/integration/test_reconciliation.py)

If the scan itself fails, the API returns HTTP 500 with `reconciliation_failed`. It should not show an empty report as a pass. A missing or wrong admin key returns 401. The CLI uses exit code 0 for clean results, 1 for mismatches and 2 when it cannot scan. It also does not create a missing database just to return a clean result. [CLI](../../scripts/reconcile_cli.py) · [ADR 0008](../../docs/adr/0008-error-model.md)

## Balanced and mismatched test evidence

These tests are in [the reconciliation integration suite](../../tests/integration/test_reconciliation.py), except the last property test.

| Case | Test | What it checks |
| --- | --- | --- |
| Empty ledger and admin key | `test_empty_reconciliation_and_credentials` | An empty ledger is clean; missing or wrong credentials are rejected. |
| Seed, transfer and reversal | `test_reconcile_seed_transfer_reversal_and_empty_wallet` | Three transactions give 1500 INR minor units on both sides. Wallet balances are 1000, 0 and 0, including the empty USD wallet. |
| Balance and posting mismatch | `test_reconciliation_reports_mismatches_without_repair` | Stored 101 versus posted 105 is reported with `wallet_balance_mismatch`, `unbalanced_transaction` and `missing_entries`. The stored value is not repaired. |
| Funding account mismatch | `test_scan_detects_drift_in_the_funding_account` | Wallets can match while funding shows expected -105 and actual -100. The report fails, the CLI exits 1 and the values stay unchanged. |
| Scan failure | `test_failed_scan_returns_redacted_problem` | A missing entries table gives an error without exposing SQL details or showing a false pass. |
| Generated transfers and drift | `test_reconciliation_matches_model_and_detects_balance_drift` | The generated ledger matches its model first. After a one-paise balance change, it reports the affected wallet. [Property test](../../tests/integration/test_reconciliation_properties.py) |

The test files show what is checked. The actual command and result are recorded in [[log]]. The browser runs and the human walkthrough are recorded separately, because one does not prove the other happened.

## Requirement-to-test example

The link I would use in a review is:

[FR-5 / issue #5](https://github.com/Jdsb06/SELab_project/issues/5) → this note → [ADR 0002, read snapshot](../../docs/adr/0002-sqlite-wal.md) → [reconciliation code](../../app/application/reconciliation.py) → `test_reconciliation_reports_mismatches_without_repair` in [the test suite](../../tests/integration/test_reconciliation.py) → [core closeout PR #64](https://github.com/Jdsb06/SELab_project/pull/64).

The [simulate-transfer skill](../../skills/simulate-transfer/SKILL.md) checks clean reconciliation after its transfer workflow. [[resources/para-evidence-conventions]] explains where we keep the run details and tested revision for these links.
