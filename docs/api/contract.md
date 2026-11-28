# API contract and launchers

`openapi.yaml` is the reviewed contract snapshot. `app.openapi()` generates the
runtime schema independently and `tests/integration/test_contract.py` compares
full parsed structures; CI must fail on drift. Edit the contract and DTO/routes
in the same reviewed change. Never override app.openapi to read the YAML or
regenerate the file inside the test. The release 1.0 core routes are implemented. The proposed extension routes retain their Stage 2 responses.

## SRS §3.3 mapping

| SRS interface | Versioned contract | Access |
| --- | --- | --- |
| POST /wallets | POST /v1/wallets | Public local demo; currency and optional existing user_id; absent owner created atomically |
| GET /wallets/{id} | GET /v1/wallets/{wallet_id} | Public local demo |
| POST /transfers | POST /v1/transfers | Public; required Idempotency-Key |
| GET /transactions/{id} | GET /v1/transactions/{txn_id} | Public local demo |
| POST /transactions/{id}/reversal | POST /v1/transactions/{txn_id}/reversal | Public local demo; required Idempotency-Key |
| GET /admin/reconciliation | GET /v1/admin/reconciliation and unversioned compatibility alias | X-Admin-Key |

Only health and the requested reconciliation alias remain unversioned. Core
wallet/transfer routes do not require user or merchant auth, as SRS §2.3 requires.
`POST /wallets` accepts `{ "currency": "INR" }` or an existing `user_id`; returns
id, user_id, currency, zero balance and created_at. No public seed/deposit endpoint.
Transfers use source_account_id, destination_account_id, currency, amount_minor.
Amounts are strict positive signed-64-bit integers; currency INR or USD. IDs are
opaque ASCII tokens, 1..128 characters matching `[A-Za-z0-9_-]+`; generated IDs
will use a type prefix plus UUID4 hex, e.g. `wal_...`. Clients preserve IDs exactly.
Unknown IDs are 404; malformed tokens are 422. Successful transactions include
entries and reversal_of/reversed_by links. Each mutation is atomic.

## Extension API

See the [EXT-6 webhook contract](../design/webhook-delivery.md) for event and delivery endpoints. The older inventory below is design history. See the [EXT-7 account statement contract](../design/account-statements.md) for the current history endpoints. For EXT-1 through EXT-4 use
[the prerequisite contract](../design/merchant-prerequisites.md) and the current
OpenAPI snapshot. In particular provisioning/rotation are local, authorization
holds precede capture, and fees are posted atomically with capture.

The supplied SRS v1.1 has no EXT identifiers/endpoints. The following is the task's
explicit extension contract, separately traceable from FR-1..5; human Stage 2
review confirms scope. All paths below are relative to /v1.

| Proposed ID | Endpoints | Auth |
| --- | --- | --- |
| EXT-1 | GET /wallets/{wallet_id}/transactions (cursor, limit 1..100) | Public |
| EXT-2 | POST /admin/api-keys; DELETE /admin/api-keys/{key_id} | AdminKey |
| EXT-3 | POST /payment-intents; GET /payment-intents/{intent_id}; POST /payment-intents/{intent_id}/capture; POST /payment-intents/{intent_id}/cancel | MerchantKey |
| EXT-4 | POST /payment-intents/{intent_id}/refunds | MerchantKey |
| EXT-5 | [Simulated payout creation and inspection](../design/payout-settlement.md) | MerchantKey |
| EXT-6 | POST /admin/fees | AdminKey |
| EXT-7 | POST /webhook-endpoints; DELETE /webhook-endpoints/{endpoint_id}; GET /events | MerchantKey |

AdminKey is header X-Admin-Key; MerchantKey is X-API-Key. The Day 3 merchant
adapter verifies hashed keys, revocation and ownership, never trusts an owner in
the request. Stub auth header presence is not credential verification for these
unimplemented routes. The core reconciliation routes require the configured
admin key. Idempotency-Key is required for extension mutations; do not use
API keys as idempotency keys. Public wallet creation is not required to be keyed.

A successful keyed retry returns the original status and JSON body, including
IDs/timestamps. Payload hash mismatch is 409. A concurrent same-key request waits
for the writer up to 5 seconds then replays or receives 503 database_busy with
Retry-After 1. Unexpected persistent claims return 409 in_flight. Keys are scoped
by operation/version/principal/resource and retained for ledger lifetime.

With `observability` enabled, extension requests share a per-client budget of
`LEDGER_EXTENSION_REQUESTS_PER_MINUTE` (default 120, range 1–10000) in each API
process. The limiter runs before extension handlers and returns
`429 rate_limited` with `Retry-After` in whole seconds. Core and static asset
routes are outside this budget. The first request opens a sixty-second window
shared by the current process. At most 4096 client addresses are tracked per
window. The client address comes from the server request scope. Deploy only
behind explicitly trusted proxy configuration if forwarding client addresses.

The `ledger.extensions` INFO logger emits JSON request metadata with UTC time,
feature, HTTP method, status, generated request ID and latency. Paths, query
strings, credentials, payloads and account identifiers are excluded.

## Request examples

```sh
curl -X POST http://127.0.0.1:8000/v1/wallets -H 'Content-Type: application/json' \
  -d '{"currency":"INR"}'
curl -X POST http://127.0.0.1:8000/v1/transfers -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: example-random-001' \
  -d '{"source_account_id":"wal_a","destination_account_id":"wal_b","currency":"INR","amount_minor":100}'
curl http://127.0.0.1:8000/admin/reconciliation -H "X-Admin-Key: $LEDGER_ADMIN_KEY"
```

Lookup returns immutable postings and a derived `reversed_by` link when present.
A keyed reversal appends one compensating transaction for a transfer or seed.
The optional reason participates in the request fingerprint. A second key for
an already reversed original returns `409 already_reversed`.

Reconciliation reads one committed snapshot. It checks debit and credit totals
per transaction and currency, reports overall totals by currency, and compares
every account balance with its postings. `wallet_comparisons` lists user
wallets. An `account_balance_mismatch` identifies a non-wallet account in the
existing `wallet_id` discrepancy field. Discrepancies produce `status: mismatch`.
A failed scan returns `500 reconciliation_failed`. Error responses use
`application/problem+json` and request IDs. Retry transient failures and uncertain
commits with the original key and payload.

## Demo seed CLI

```sh
LEDGER_ENV=demo ALLOW_SEEDING=true LEDGER_DATABASE="$demo_dir/ledger.sqlite" \
  .venv/bin/python -m app.cli seed --wallet wal_ID --amount 10000
```

The launcher uses the same ledger service and provider as HTTP. It requires an
existing database under the system temporary directory, both demo settings, and an
unused wallet with no entries and a zero balance. It debits the currency's system
funding account and credits the wallet in the same protected transaction. The
unique seed index protects against repeated and concurrent calls. Successful output
is the committed transaction as JSON. Rejections return a nonzero exit code.
