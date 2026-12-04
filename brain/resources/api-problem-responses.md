---
title: Ledger API problem responses
type: research
created: 2026-12-05
requirements: [NFR-3, NFR-4, SE-7, EXT-8]
sources:
  - "docs/api/errors.md"
  - "openapi.yaml"
  - "app/main.py"
  - "tests/security/test_core_api.py"
  - "tests/integration/test_reconciliation.py"
  - "tests/integration/test_merchant_closeout.py"
---

# Ledger API problem responses

Clients use the HTTP status and stable `code` to choose the next action. The
response uses `application/problem+json` and carries `type`, `title`,
`status`, `detail`, `instance`, `code` and `request_id`. The request ID also
appears in `X-Request-ID` for correlation. Error handlers use controlled
messages for invalid input and storage failures. A failed reconciliation scan
returns a problem response, while a completed scan reports any mismatches in
the reconciliation result. [Error contract](../../docs/api/errors.md) ·
[Handlers](../../app/main.py) · [[resources/reconciliation]]

## When to retry

Repair malformed JSON or invalid fields before retrying a 400 or 422. Supply
appropriate credentials after a 401, and check access or the resource after
a 403 or 404. A 409 changed-payload conflict needs a new operation decision.
For transient `in_flight` or `database_busy` outcomes, respect `Retry-After`
and replay the original keyed operation within a bounded retry budget.
Enabled extension rate limits can also return `Retry-After` on 429.
[Error catalog](../../docs/api/errors.md) · [[resources/transfer-idempotency]]

The API tests cover malformed input, authentication and error metadata. The
reconciliation suite verifies a redacted scan failure. The merchant closeout
suite verifies that throttling leaves the ledger unchanged.
[API tests](../../tests/security/test_core_api.py) ·
[Reconciliation tests](../../tests/integration/test_reconciliation.py) ·
[Extension tests](../../tests/integration/test_merchant_closeout.py)
