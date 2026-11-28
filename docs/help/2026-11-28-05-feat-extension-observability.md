# Extension observability

```text
.env.example                                |   1 +
 app/api/contracts.py                        |  14 +
 app/extensions/config.py                    |  11 +-
 app/extensions/history_api.py               |   4 +-
 app/extensions/merchant_api.py              |   4 +-
 app/extensions/observability.py             |  55 ++
 app/extensions/payment_api.py               |   3 +-
 app/extensions/payout_api.py                |  11 +-
 app/extensions/webhook_api.py               |   3 +-
 app/main.py                                 |  26 +
 docs/api/contract.md                        |  13 +
 frontend/src/generated.ts                   | 614 ++++++++++++++++++-
 openapi.yaml                                | 910 +++++++++++++++++++++++++++-
 tests/integration/test_merchant_closeout.py |  41 ++
 14 files changed, 1679 insertions(+), 31 deletions(-)
```

## 1. What changed

Add opt-in client request limits, structured redacted metadata and the 429 OpenAPI response.

## 2. Why

EXT-8 requires documented bounds and redacted evidence for extension traffic.

## 3. How it works

Charge live extension requests before their handlers. Redacted JSON contains a generated request ID, feature, method, elapsed time and status. Send Retry-After on rejection.

## 4. How it was verified

The HTTP regression checks rate exhaustion, unchanged merchant balance, accessible core health and credential-free log output.

## 5. Risks, edge cases, and what could break

Limits are local to one process. A reverse proxy must be explicitly trusted before forwarded client addresses are used.

## 6. Rollback / how to revert safely

Disable observability in the feature configuration to remove its limiter and log emission.

## 7. Traceability row

EXT-8 → [#45](https://github.com/Jdsb06/SELab_project/issues/45) → proposed closeout PR → [HTTP tests](../../tests/integration/test_merchant_closeout.py) → local-check → PENDING-HUMAN: Limits decision and test review.

## 8. Suggested owner and Conventional Commit message

Suggested owner D. feat(api): limit extension traffic and log request metadata.
