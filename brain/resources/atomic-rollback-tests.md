---
title: Atomic rollback tests
type: research
created: 2026-12-04
requirements: [FR-2, NFR-2, TQ-2]
sources:
  - "tests/integration/test_atomic_transfer.py"
  - "app/providers/sqlite/ledger.py"
  - "app/providers/sqlite/__init__.py"
  - "https://www.sqlite.org/lang_conflict.html#abort"
---

# Atomic rollback tests

AI-assisted draft for Kanav Kumar's source review.

A transfer needs to save a transaction, both ledger entries, both wallet balances, and the idempotency result together. If one write fails before commit, the whole attempt should roll back.

The test starts with 100 paise in the sender's wallet and zero in the recipient's wallet. It tries to move 20 paise. In the test database, a trigger fails the first balance update after the transaction and entries have been inserted. SQLite stops that statement, then the provider rolls back the full write transaction. [Test](../../tests/integration/test_atomic_transfer.py#L35) · [Write order](../../app/providers/sqlite/ledger.py#L190) · [Rollback](../../app/providers/sqlite/__init__.py#L82)

The API returns HTTP 500. The important proof is `assert counts(database) == before`. It checks that the transaction, entry, idempotency key and event counts stayed the same. The next two assertions check both balances are still 100 and zero. After the trigger is removed, the same request with the same key returns HTTP 201. The failed attempt left the key available for a retry.

[Rollback requirement #7](https://github.com/Jdsb06/SELab_project/issues/7) · [Atomicity tests #18](https://github.com/Jdsb06/SELab_project/issues/18) · [[resources/transfer-idempotency]]
