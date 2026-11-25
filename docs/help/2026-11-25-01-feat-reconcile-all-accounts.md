# Reconcile all accounts

```text
README.md                                |  6 +++
 app/application/reconciliation.py        | 12 +++---
 app/providers/sqlite/__init__.py         | 15 +++++--
 docs/api/contract.md                     |  8 ++--
 scripts/reconcile_cli.py                 | 31 ++++++++++++++
 tests/integration/test_reconciliation.py | 69 +++++++++++++++++++++++++++++++-
 6 files changed, 127 insertions(+), 14 deletions(-)
```

## 1. What changed

`reconcile()` now derives and verifies balances for every account it reads.
Both admin GET routes keep their existing response structure and report funding
account drift under `account_balance_mismatch`. `SQLiteProvider.read()` opens a
file-backed database in SQLite read-only mode. `scripts/reconcile_cli.py` exposes
the same scan to operators with local file access. No migration is involved.

## 2. Why

FR-5 requires one consistent administrative scan. The Day 4 acceptance criteria
include accounts such as system funding whose stored balances were previously
skipped. A second scan or separate CLI SQL implementation could produce a
different result under concurrent writes. Both entry points use the same
provider snapshot and calculation, consistent with the SE-6 boundary.

## 3. How it works

The API checks the configured admin credential. The CLI opens an existing file
using the caller's local permissions. Both invoke `reconcile()`, which reads
account rows, transaction headers, and entries inside one query-only read
transaction. It groups debits and credits by transaction and currency and
derives each account's balance as credits minus debits. It records non-wallet
drift in `mismatches` and includes every user wallet in `wallet_comparisons`.
The CLI prints a JSON report and exits 0 for a clean scan, 1 for detected
discrepancies, or 2 with stderr for a failed scan.

## 4. How it was verified

`.venv/bin/python -m pytest -q tests/integration/test_reconciliation.py -k
'funding_account or clean_and_missing'` initially failed with the missing
funding discrepancy and absent CLI. The finished tests edit a seed debit after
dropping one trigger in a disposable database and assert the funding account
ID, both signed amounts, and preservation of the corrupt data. They compare
healthy and discrepant CLI output to the API and check a missing file stays
absent. `make check` passed all 186 tests with 95.60% branch-aware coverage.
`make build` and `.venv/bin/python -m scripts.reconcile_cli --help` passed.

## 5. Risks, edge cases, and what could break

An incomplete scan returns a redacted API error or nonzero CLI exit. SQLite
WAL readers need access to any live WAL and shared-memory files. Keep the
database and its sidecars together when moving an offline copy. Seed funding
can have a negative reconciled balance. Aggregate report values can exceed the
size of an individual stored amount and are calculated exactly.

## 6. Rollback / how to revert safely

Revert this commit to restore the previous account-balance scan and remove the
CLI command. No migrations, account corrections, or ledger repairs are needed.
An operator relying on the CLI exit codes should update any job calling it before
the revert.

## 7. Traceability row

| Requirement | Issue | PR | Test | Skill | Brain note |
| --- | --- | --- | --- | --- | --- |
| FR-5, NFR-5, TQ-8, SE-6 | [#5](https://github.com/Jdsb06/SELab_project/issues/5) | Pending Day 4 core PR | [Snapshot, trigger bypass, and CLI](../../tests/integration/test_reconciliation.py) | [local-check](../../skills/local-check/SKILL.md) | PENDING-HUMAN: Record the all-account reconciliation, deliberate corruption, and CLI exit-code evidence. |

## 8. Suggested owner and Conventional Commit message

Suggested owner A (@Ayush-patel9), with a provider and operational review.
Commit `feat(reconcile): audit every account and add a local CLI`.
