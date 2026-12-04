# 0010. Transactional outbox and HMAC webhooks

- Status: Accepted technical design; human evidence pending
- Date: 2026-11-23
- Decision makers: A/B/C/D at Stage 2 review
- Requirements: Financial_Ledger_SRS_2.pdf v1.1; see context and linked design

## Context and problem statement

Sending before commit can notify rolled-back changes, while sending after commit without a queue can lose notifications.

## Decision drivers

Financial correctness, auditable history, deterministic testing and Stage 2 scope.

## Considered options

Synchronous webhook in ledger transaction; fire-and-forget after commit; durable outbox with worker leases.

## Decision outcome

Insert events/deliveries with the financial commit. Worker claims a 10-second lease, commits before network I/O and records outcomes afterward. At-least-once delivery uses stable event ID and UNIQUE(event_id,endpoint_id). HMAC-SHA256 signs timestamp-dot-raw-body with externally configured secret reference. Timestamp window 300 seconds, constant-time comparison, event-ID deduplication at receiver. HTTPS only, no redirects or private destinations, 3-second request timeout, six attempts total (1/2/4/8/16-second retry delays), then DEAD. Reclaim expired leases.

## Consequences

Crash/retry may duplicate deliveries, so receivers must deduplicate. Secret rotation must preserve verification during transition. Destination DNS/IP checks and bounded payloads protect the local worker from SSRF. Stage 2 ships only schemas/ports; no worker or signing logic is claimed.

## Validation

See [architecture](../design/architecture.md), [data model](../design/data-model.md)
and [test plan](../testing/test-plan.md). Stage 2 validates schema/infrastructure;
Day 3 must prove the described financial behavior before marking its issues done.

## Brain evidence

[[resources/webhook-delivery-contract]] ([transactional outbox and receiver contract](../../brain/resources/webhook-delivery-contract.md))
covers atomic event recording, leases, retries, signature verification and
stable event IDs. [[resources/atomic-rollback-tests]] links the test that
checks outbox counts after a failed financial write.
