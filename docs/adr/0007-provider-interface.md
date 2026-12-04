# 0007. Provider ports and one unit of work

- Status: Accepted technical design; human evidence pending
- Date: 2026-11-23
- Decision makers: A/B/C/D at Stage 2 review
- Requirements: Financial_Ledger_SRS_2.pdf v1.1; see context and linked design

## Context and problem statement

SE-6/NFR-5 require isolated persistence and external dependencies; splitting writes over connections would violate FR-2.

## Decision drivers

Financial correctness, auditable history, deterministic testing and Stage 2 scope.

## Considered options

Raw SQLite in route handlers; generic ORM repository; explicit domain-oriented ABC ports.

## Decision outcome

Define LedgerRepository, IdempotencyStore, Clock, IdGenerator, EventOutbox and WebhookTransport as abstract classes in app/providers/interfaces.py. SQLiteProvider currently provides connections and atomic migrations only. Day 3 adapters implement ports using a single shared request unit. Services receive ports through composition, never construct SQLite connections or HTTP clients themselves.

## Consequences

Tests can use deterministic ports and disposable databases. A provider must prove atomicity rather than just implement method signatures. The skeleton intentionally does not pretend to be a working ledger. Switching providers requires conformance tests and new migration strategy.

## Validation

See [architecture](../design/architecture.md), [data model](../design/data-model.md)
and [test plan](../testing/test-plan.md). Stage 2 validates schema/infrastructure;
Day 3 must prove the described financial behavior before marking its issues done.

## Brain evidence

[[resources/wallet-seed-funding]] ([demo seed workflow](../../brain/resources/wallet-seed-funding.md)) shows the CLI reaching the ledger through the application service and links the CLI implementation.

PENDING-HUMAN: Distill the provider interfaces, their composition and the shared unit of work.

[[resources/reconciliation]] ([read-provider example](../../brain/resources/reconciliation.md#what-the-check-verifies)) adds a concrete application-to-provider snapshot example. This draft supports the read boundary; the full write-unit/composition citation remains open.
