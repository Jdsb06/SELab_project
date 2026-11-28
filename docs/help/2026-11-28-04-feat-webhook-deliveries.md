# Webhook deliveries

```text
app/api/contracts.py                               |   38 +-
 app/extensions/config.py                           |    6 +-
 app/extensions/webhook_api.py                      |   93 ++
 app/extensions/webhooks.py                         |  143 ++
 app/main.py                                        |    9 +-
 app/providers/sqlite/__init__.py                   |   14 +-
 app/providers/sqlite/ledger.py                     |    8 +-
 .../sqlite/migrations/0004_webhook_attempts.sql    |   11 +
 app/providers/sqlite/webhooks.py                   |  170 ++
 app/providers/webhook_transport.py                 |  105 ++
 app/providers/webhooks.py                          |   69 +
 app/webhook_worker.py                              |   39 +
 docs/api/contract.md                               |    2 +-
 docs/design/webhook-delivery.md                    |   38 +
 docs/user-guide-dashboard.md                       |   10 +-
 frontend/src/App.tsx                               |    5 +-
 frontend/src/Panels.tsx                            |   11 -
 frontend/src/WebhookDeliveries.tsx                 |  114 ++
 frontend/src/generated.ts                          | 1233 +++++++++++++-
 frontend/src/pages.test.tsx                        |   50 +-
 openapi.yaml                                       | 1720 ++++++++++++++++++--
 tests/integration/test_webhook_closeout.py         |  160 ++
 22 files changed, 3877 insertions(+), 171 deletions(-)
```

## 1. What changed

Add merchant webhook subscriptions, a durable outbox, leased delivery, retained attempt logs, terminal replay, and dashboard inspection.

## 2. Why

EXT-6 and EXT-9 require signed, inspectable deliveries under ADR 0010.

## 3. How it works

Queue subscriptions in the financial commit. Claim and fence one attempt before releasing the writer. Resolve and validate every address, pin the TLS connection to an approved address and sign the original bytes. Replay retains attempt history and event identity.

## 4. How it was verified

Integration exercises registration, owner isolation, signature bytes, exact keyed replay, bounded retries, dead-letter state and disable. Browser UI calls documented inspection and replay paths.

## 5. Risks, edge cases, and what could break

Delivery is at least once. A receiver must deduplicate stable IDs. Separately configure and run the worker. Local acceptance uses an injected receiver under the unchanged outbound destination rules.

## 6. Rollback / how to revert safely

Stop the worker and disable the webhooks feature. Retain the migration and delivery evidence for databases that already applied it.

## 7. Traceability row

EXT-6 → [#43](https://github.com/Jdsb06/SELab_project/issues/43) → proposed closeout PR → [webhook tests](../../tests/integration/test_webhook_closeout.py) → local-check → PENDING-HUMAN: ADR 0010 review and receiver walkthrough.

## 8. Suggested owner and Conventional Commit message

Suggested owner D. feat(webhooks): deliver inspectable merchant events.
