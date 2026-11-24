---
title: SQLite Concurrency
type: research
created: 2026-11-24
requirements: [FR-3, NFR-2]
sources:
  - "https://www.sqlite.org/lang_transaction.html"
  - "https://www.sqlite.org/wal.html"
  - "https://www.sqlite.org/isolation.html"
---

# SQLite Concurrency

## Research question

FR-3 (Concurrent Balance Mutability): How can we safely handle multiple simultaneous incoming and outgoing transfers on the same wallet without race conditions or incorrect balances?

## What the primary sources establish

1. SQLite allows multiple readers at the same time but only one active writer.
2. WAL (Write-Ahead Logging) allows reading and writing to happen concurrently, but it does not allow multiple writers simultaneously.
3. SQLite transactions allow changes to be committed together or rolled back. Our application must include all related financial changes in the same transaction.
4. A busy database can cause `SQLITE_BUSY`, so the application needs a bounded timeout or safe retry strategy.
5. `BEGIN IMMEDIATE` starts a write transaction immediately instead of waiting until the first write statement.

## My example of two concurrent transfers

Assume a wallet has ₹800 and two transfer requests arrive at nearly the same time. Both want to withdraw ₹500.

If both requests read the old balance without proper transaction handling, they could both think enough money is available.

With our chosen approach, one transfer gets writer access first. It checks the balance and commits the ₹500 transfer, leaving ₹300.

The second transfer must wait or retry in a new transaction. It then checks the updated balance and finds that ₹500 is no longer available, so it is rejected.

This prevents the wallet from becoming negative or losing track of its balance.

## Why our team chose `BEGIN IMMEDIATE`

Our ledger operations involve both reading and writing. Before transferring money, we must first check the wallet's available balance.

With `BEGIN IMMEDIATE`, SQLite attempts to start the write transaction before that balance check.

This helps prevent another writer from changing the balance between our check and our update.

The application must still keep the balance check, transaction record, debit/credit entries, and balance updates inside one database transaction.

## What this does not guarantee

Using `BEGIN IMMEDIATE` and WAL alone does not make the financial application completely safe.

- We still need to reject transfers that exceed the available balance.
- We need idempotency keys so repeated requests do not cause duplicate transfers.
- We need to handle database-busy errors and timeouts safely.
- We must ensure debit and credit entries balance correctly.
- If an operation fails, the application must roll back its incomplete transaction.

## Tests we need on Day 3

1. Attempt two withdrawals of ₹500 from the same wallet containing ₹800. Verify that only one succeeds.
2. Send multiple incoming transfers simultaneously and check that no credit is lost.
3. Run an incoming and an outgoing transfer concurrently and verify the final balance.
4. Inject an error during a transfer and verify that the database contains no partial transaction.
5. Submit two requests with the same idempotency key simultaneously and verify that money is moved only once.

## Related notes and project issues

### Main requirement
- [FR-3: Concurrent wallet writes](https://github.com/Jdsb06/SELab_project/issues/3)

### Related requirements
- [NFR-2: Rollback, checked arithmetic and nonnegative wallets](https://github.com/Jdsb06/SELab_project/issues/7)
- [NFR-1: Correctness, bounded tests and measured workloads](https://github.com/Jdsb06/SELab_project/issues/6)

### Testing requirements
- [TQ-2: Atomicity and rollback integration tests](https://github.com/Jdsb06/SELab_project/issues/18)
- [TQ-4: Negative and concurrency tests](https://github.com/Jdsb06/SELab_project/issues/20)
- [TQ-3: FR-1 through FR-5 system tests](https://github.com/Jdsb06/SELab_project/issues/19)

### Design documentation
- [ADR 0002: SQLite and WAL](https://github.com/Jdsb06/SELab_project/blob/design_features/docs/adr/0002-sqlite-wal.md)
- [Stage 2 Test Plan](https://github.com/Jdsb06/SELab_project/blob/design_features/docs/testing/test-plan.md)

### Related implementation evidence
- [ADR 0004 — Persistent idempotency](../../docs/adr/0004-idempotency.md)
- [FR-2 — Idempotent keyed transfer and replay](https://github.com/Jdsb06/SELab_project/issues/2)
