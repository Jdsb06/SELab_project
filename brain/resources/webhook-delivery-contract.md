---
title: Webhook delivery and the transactional outbox
type: research
created: 2026-12-05
requirements: [EXT-6, NFR-3, NFR-4, SE-6]
sources:
  - "docs/design/webhook-delivery.md"
  - "app/providers/sqlite/webhooks.py"
  - "app/webhook_worker.py"
  - "tests/integration/test_webhook_closeout.py"
  - "tests/unit/test_webhook_transport.py"
---

# Webhook delivery and the transactional outbox

The financial write records the outbox event and eligible deliveries in its
database transaction. This keeps a failed financial write from leaving a
delivery behind and lets the worker find committed events after a restart.
The worker claims delivery with a ten-second lease, completes that database
operation, then performs network I/O. Expired leases allow another attempt.
Delivery allows up to six attempts, with retry delays of 1, 2, 4, 8 and 16
seconds before the terminal state.
[Delivery design](../../docs/design/webhook-delivery.md) ·
[SQLite delivery provider](../../app/providers/sqlite/webhooks.py) ·
[Worker](../../app/webhook_worker.py) · [[resources/atomic-rollback-tests]]

## What the receiver relies on

The receiver verifies the HMAC-SHA256 signature over the timestamp and raw
body, enforces the documented 300-second freshness window, and deduplicates
by stable event ID. An operator replay starts a new delivery
cycle while retaining that event ID. The worker applies the documented
HTTPS destination rules and bounded network timeouts.
[Delivery contract](../../docs/design/webhook-delivery.md) ·
[Signature, replay and owner-scope test](../../tests/integration/test_webhook_closeout.py) ·
[Transport tests](../../tests/unit/test_webhook_transport.py)

The tests verify the local receiver and transport policy. The team's manual
dashboard evidence records the status of an approved external HTTPS receiver.
[Dashboard acceptance](../../docs/testing/dashboard-manual-acceptance.md)
