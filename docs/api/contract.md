# API contract and launchers

`openapi.yaml` is the reviewed contract snapshot. `app.openapi()` generates the
runtime schema independently and `tests/integration/test_contract.py` compares
full parsed structures; CI must fail on drift. Edit the contract and DTO/routes
in the same reviewed change. Never override app.openapi to read the YAML or
regenerate the file inside the test. Stage 2 routes return 501 problem responses;
this is a design contract, not implemented financial functionality.

## SRS §3.3 mapping

| SRS interface | Versioned contract | Access |
| --- | --- | --- |
| POST /wallets | POST /v1/wallets | Public local demo; currency and optional existing user_id; absent owner created atomically on Day 3 |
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

## Proposed EXT inventory

The supplied SRS v1.1 has no EXT identifiers/endpoints. The following is the task's
explicit extension contract, separately traceable from FR-1..5; human Stage 2
review confirms scope. All paths below are relative to /v1.

| Proposed ID | Endpoints | Auth |
| --- | --- | --- |
| EXT-1 | GET /wallets/{wallet_id}/transactions (cursor, limit 1..100) | Public |
| EXT-2 | POST /admin/api-keys; DELETE /admin/api-keys/{key_id} | AdminKey |
| EXT-3 | POST /payment-intents; GET /payment-intents/{intent_id}; POST /payment-intents/{intent_id}/capture; POST /payment-intents/{intent_id}/cancel | MerchantKey |
| EXT-4 | POST /payment-intents/{intent_id}/refunds | MerchantKey |
| EXT-5 | POST /payouts | MerchantKey |
| EXT-6 | POST /admin/fees | AdminKey |
| EXT-7 | POST /webhook-endpoints; DELETE /webhook-endpoints/{endpoint_id}; GET /events | MerchantKey |

AdminKey is header X-Admin-Key; MerchantKey is X-API-Key. The Day 3 merchant
adapter verifies hashed keys, revocation and ownership, never trusts an owner in
the request. Stub auth header presence is not credential verification for these
unimplemented routes. The empty reconciliation stub verifies the configured
admin key now. Idempotency-Key is required for extension mutations; do not use
API keys as idempotency keys. Public wallet creation is not required to be keyed.

A successful keyed retry returns the original status and JSON body, including
IDs/timestamps. Payload hash mismatch is 409. A concurrent same-key request waits
for the writer up to 5 seconds then replays or receives 503 database_busy with
Retry-After 1. Unexpected persistent claims return 409 in_flight. Keys are scoped
by operation/version/principal/resource and retained for ledger lifetime.

## Request examples

```sh
curl -X POST http://127.0.0.1:8000/v1/wallets -H 'Content-Type: application/json' \
  -d '{"currency":"INR"}'
curl -X POST http://127.0.0.1:8000/v1/transfers -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: example-random-001' \
  -d '{"source_account_id":"wal_a","destination_account_id":"wal_b","currency":"INR","amount_minor":100}'
curl http://127.0.0.1:8000/admin/reconciliation -H "X-Admin-Key: $LEDGER_ADMIN_KEY"
```

Business calls return 501 today. Day 3 reconciliation reports debit_totals and
credit_totals by currency, wallet_comparisons and affected mismatches; a scan
failure must return 500, not the empty stub. Errors use application/problem+json,
with stable codes detailed in ADR-0008 and schema examples. Retry only transient
failures with the original key. Clients must not infer transaction failure from
an interrupted response after commit.

## Seed CLI design (Day 3 launcher, not implemented today)

`LEDGER_ENV=demo LEDGER_ALLOW_SEED=1 LEDGER_DATABASE=/tmp/demo.sqlite python -m
app.cli.seed_wallet --wallet-id wal_ID --amount-minor 10000`.
The launcher uses the same provider/config and LedgerService as HTTP. It checks
explicit disposable-demo flags, wallet existence/kind, zero balance and no prior
entries, creates/reuses same-currency system funding, then commits a balanced
SEED once. Database unique seed index arbitrates repeat/concurrent calls. Exit 0
returns seed transaction ID; invalid mode, amount, used wallet or database failure
exits nonzero. CLI must never issue direct account balance SQL outside LedgerService.
It will not run without both demo flags; no production funding mode exists.
