# API error catalog

The API returns handled errors as `application/problem+json`. Use the
`code` field for programmatic decisions and the HTTP status for broad
classification. The body includes `type`, `title`, `status`, `detail`,
`instance`, `code`, and `request_id`. The response's `X-Request-ID` identifies
the attempt. Capture that ID without storing credentials or request bodies.

| HTTP status | Code | What to check |
| --- | --- | --- |
| 400 | `invalid_request` | Fix malformed JSON or supply the required JSON content type on wallet creation and transfers. |
| 401 | `invalid_api_key` | Check that the configured admin or merchant credential is present and valid. |
| 403 | `forbidden` | Check whether the credential is authorized for the operation or resource. |
| 404 | `not_found` | Check the resource ID, access scope and enabled extension flags. Some owner-scoped lookups return 404 for another owner's record. |
| 409 | `idempotency_conflict` | The same key was used with a different payload in its request scope. Compare against the original operation before sending anything again. |
| 409 | `in_flight` | A request claim exists. Wait for `Retry-After` and retry the original keyed request within a bounded budget. |
| 409 | `insufficient_funds`, `already_reversed` | The debit could not be applied, or the original already has a reversal. Inspect wallet or transaction state. |
| 409 | `invalid_state`, `refund_limit` | Inspect the payment or delivery state, or check the captured and already refunded amounts. |
| 422 | `validation_error`, `currency_mismatch` | Check required headers, amount bounds, ID format, and currency consistency. |
| 429 | `rate_limited` | Wait for `Retry-After` before retrying. Applies to enabled extensions when observability is configured. |
| 500 | `internal_error`, `reconciliation_failed` | Record the request ID and ask an operator to check the ledger and service health. |
| 503 | `database_busy` | Wait for `Retry-After`, then replay the original keyed request if the retry budget permits. |

A successful reconciliation response can report `status: mismatch` with
discrepancy details. Treat this as a financial consistency finding. A failed
scan returns `500 reconciliation_failed` and provides no reconciliation result.

See the [API contract](contract.md) for endpoint schemas and
[idempotency and retries](idempotency-and-retries.md) for a client retry sequence.
