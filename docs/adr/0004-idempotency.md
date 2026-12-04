# 0004. Persistent scoped idempotency and in-flight handling

- Status: Accepted technical design; human evidence pending
- Date: 2026-11-23
- Decision makers: A/B/C/D at Stage 2 review
- Requirements: Financial_Ledger_SRS_2.pdf v1.1; see context and linked design

## Context and problem statement

FR-2 requires same-result replay across restart and concurrent same-key requests. An in-memory cache or independently committed claim can lose correctness.

## Decision drivers

Financial correctness, auditable history, deterministic testing and Stage 2 scope.

## Considered options

Volatile key cache; committed reservations with leases; claim and completion within the financial transaction.

## Decision outcome

Primary key is (scope,key); scope includes operation/version, resource ID and authenticated principal, or public for unauthenticated core routes. Hash validated canonical JSON using SHA-256. Under BEGIN IMMEDIATE compare hash, replay stored successful status/body or reject 409 idempotency_conflict. New claims, ledger effects, outbox and COMPLETED response commit together. Waiters serialize, then replay; 5-second lock expiry returns 503. Unexpected persistent IN_FLIGHT returns 409 in_flight with Retry-After 1 and operator diagnosis, never takeover. Keep successful rows for ledger lifetime, no TTL. Roll back failed claims.

## Consequences

Lost responses are safely replayable. Successful replays emit no extra events and use original IDs. No visible in-flight rows normally survive crash. Public scope is consistent with the local SRS but clients must use random unique keys. Response schema changes must preserve historical stored responses.

## Validation

See [architecture](../design/architecture.md), [data model](../design/data-model.md)
and [test plan](../testing/test-plan.md). Stage 2 validates schema/infrastructure;
Day 3 must prove the described financial behavior before marking its issues done.

## Brain evidence

[[resources/transfer-idempotency]] ([transfer research](../../brain/resources/transfer-idempotency.md))
records the reasoning behind exact replay, changed-payload conflicts, and
atomic rollback of the transfer and its saved response.
