---
title: Atomic rollback tests
type: research
created: 2026-12-04
requirements: [FR-2, NFR-2, TQ-2]
sources:
  - "tests/integration/test_atomic_transfer.py"
  - "app/providers/sqlite/ledger.py"
  - "app/providers/sqlite/__init__.py"
  - "app/providers/interfaces.py"
  - "app/application/ledger.py"
  - "https://www.sqlite.org/lang_conflict.html#abort"
---

# Atomic rollback tests

**Research owner: Kanav Kumar.** The team reported in-person source sign-off on 5 December 2026.

A transfer needs to save a transaction, both ledger entries, both wallet balances, and the idempotency result together. If one write fails before commit, the whole attempt should roll back.

The test starts with 100 paise in the sender's wallet and zero in the recipient's wallet. It tries to move 20 paise. In the test database, a trigger fails the first balance update after the transaction and entries have been inserted. SQLite stops that statement, then the provider rolls back the full write transaction. [Test](../../tests/integration/test_atomic_transfer.py#L35) · [Write order](../../app/providers/sqlite/ledger.py#L190) · [Rollback](../../app/providers/sqlite/__init__.py#L82)

The API returns HTTP 500. The important proof is `assert counts(database) == before`. It checks that the transaction, entry, idempotency key and event counts stayed the same. The next two assertions check both balances are still 100 and zero. After the trigger is removed, the same request with the same key returns HTTP 201. The failed attempt left the key available for a retry.

[Rollback requirement #7](https://github.com/Jdsb06/SELab_project/issues/7) · [Atomicity tests #18](https://github.com/Jdsb06/SELab_project/issues/18) · [[resources/transfer-idempotency]]

## The shared write transaction

The transfer service receives a `LedgerProvider`. The SQLite adapter opens a
writer transaction and gives the service a single session for the key claim,
postings, balance updates and saved response. Its transaction boundary rolls
back these writes together when a statement fails. Reconciliation uses the
same provider's read boundary for a committed snapshot. These boundaries let
the application describe the operation while the adapter controls SQLite
connections and transaction lifetime. [Provider ports](../../app/providers/interfaces.py) ·
[SQLite provider](../../app/providers/sqlite/__init__.py) ·
[Ledger service](../../app/application/ledger.py) · [[resources/reconciliation]]
