# 0002. SQLite WAL and BEGIN IMMEDIATE concurrency

- Status: Accepted technical design; human evidence pending
- Date: 2026-11-23
- Decision makers: A/B/C/D at Stage 2 review
- Requirements: Financial_Ledger_SRS_2.pdf v1.1; see context and linked design

## Context and problem statement

FR-2/3 and NFR-2 need atomic read-check-write operations. WAL alone does not prevent two requests from checking the same old balance.

## Decision drivers

Financial correctness, auditable history, deterministic testing and Stage 2 scope.

## Considered options

Deferred transactions with optimistic retry; BEGIN IMMEDIATE single-writer units; external database/row locking.

## Decision outcome

Use a file-backed SQLite WAL database, foreign_keys ON, synchronous FULL and busy_timeout 5000 ms per connection. BEGIN IMMEDIATE acquires the write reservation before funds/idempotency checks. Repository, key store and outbox share that connection and commit once. Reconciliation uses an explicit read snapshot. Migrate before serving.

## Consequences

Single-writer throughput is bounded but correctness is straightforward. Lock expiry maps to 503 database_busy with Retry-After 1; no partial success. Test retries at most three with original keys. In-memory SQL tests cannot establish WAL contention; file-backed parallel tests are required on Day 3. TBD-2 locking closed.

## Validation

See [architecture](../design/architecture.md), [data model](../design/data-model.md)
and [test plan](../testing/test-plan.md). Stage 2 validates schema/infrastructure;
Day 3 must prove the described financial behavior before marking its issues done.

## Brain evidence

Vault citation [[resources/sqlite-concurrency]] ([open the research note](../../brain/resources/sqlite-concurrency.md)).

The research supports using SQLite WAL and BEGIN IMMEDIATE
to protect read-check-write operations during wallet transfers.

It also identifies important limitations: SQLite allows only
one writer, database busy errors require bounded handling,
and application-level balance and idempotency checks are
still necessary.

[[resources/reconciliation]] ([snapshot and drift checks](../../brain/resources/reconciliation.md#what-the-check-verifies)) explains why accounts, transactions and postings must come from one committed read snapshot. This new Dayal draft awaits author and peer review.
