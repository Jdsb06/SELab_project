# Merchant prerequisites: EXT-1 through EXT-4

27 November 2026. Implementation baseline: `f46785e`. The team directed work
from this baseline using v1.2 authorization holds and waived reading the two
unavailable project brief/workflow PDFs for this work. SRS v1.1, the v1.2
amendment, and the existing webhook ADR remain applicable. This document
supersedes the older proposed EXT numbering and the no-holds payment draft.
Dashboard EXT-9 and EXT-5 through EXT-8 remain separate work.

## Activation and compatibility

`LEDGER_EXTENSIONS` is a comma-separated allowlist: `merchants`, `payments`,
`fees`, `refunds`. Empty means disabled. Payments depend on merchants; fees
and refunds depend on payments. Reject unknown names or missing dependencies
at startup. Disabled extension routes return 404. Existing core routes retain
their request, response, credential, and ledger semantics. History is never
deleted when a module is disabled. Unexpired reservations remain protected
against debits even when payment HTTP routes are disabled, until their recorded
expiry. This prevents a flag change from spending already committed holds.

## EXT-1: merchants and credentials

Local CLI commands provision a merchant, its zero-balance MERCHANT account,
and a credential atomically, rotate one credential atomically, or revoke it.
Operators supply a high-entropy key through `LEDGER_MERCHANT_KEY`; commands
never print it. Keys must use `mk_` plus at least 32 URL-safe characters.
Persist SHA-256 digests only. The random key has sufficient entropy for a
one-way digest; it is not a human password. API responses expose metadata only.
The proposed raw-key-issuing HTTP endpoint is removed from the contract.

`GET /v1/merchants/{merchant_id}` authenticates `X-API-Key` and returns that
merchant's accounts. `GET /v1/admin/api-keys?merchant_id=...` and
`DELETE /v1/admin/api-keys/{key_id}` use the existing configured admin key.
Provisioning and rotation stay local. Revocation is repeatable, and later
authentication fails. A principal comes from the stored key owner, never from
the request body. Cross-merchant resource access returns 403; unknown resources
return 404. HTTP errors never echo credentials or database details.

## EXT-2: intents, holds and capture

Merchant-key-authenticated routes:

| Method and path | Behavior |
| --- | --- |
| POST /v1/payment-intents | Idempotently create an intent for an account owned by the principal. Body: merchant_account_id, currency, amount_minor. |
| GET /v1/payment-intents/{id} | Inspect state, payer, expiry, capture link, captured/refunded amounts and fee. |
| POST /v1/payment-intents/{id}/confirm | Authorize the full intent amount against payer_account_id; reserve funds for 600 seconds. |
| POST /v1/payment-intents/{id}/capture | Capture once, for the full authorized amount. An optional amount_minor must equal the authorized amount. |
| POST /v1/payment-intents/{id}/cancel | Cancel CREATED or AUTHORIZED intent and release its reservation. |

State transitions are CREATED -> AUTHORIZED -> CAPTURED, CREATED/AUTHORIZED
-> CANCELLED, and expired AUTHORIZED -> EXPIRED. A read derives EXPIRED from
the injected UTC clock; expiry requires no background job. Capture/confirm
after expiry is rejected. Capture, cancellation and concurrent authorizations
share the ledger's `BEGIN IMMEDIATE` unit of work. Confirm requires an existing
USER_WALLET in the same currency and checks its balance less all live holds.
The core's provider port also exposes live reserved funds so public transfers
and reversals cannot consume them. Confirmation changes no ledger balance;
capture releases its hold and posts balanced entries in one transaction.

Mutations require printable ASCII Idempotency-Key (1..255 characters). Scope
includes version, operation, merchant and intent. Canonical request hashes,
exact successful status/body, and successful keys persist for ledger lifetime.
Replay precedes state validation, returns the original response even after a
later transition, and creates no new entry/event. Changed payload is 409.
Errors roll back claims and every financial/state write. Lock timeout is the
existing 503 with Retry-After; invalid state/expiry/funds are 409, malformed
input/currency/over-capture are 422. There is no automatic financial retry.

## EXT-3: fees

With `fees` enabled, `LEDGER_PLATFORM_FEE_BPS` is an integer from 0 through
10000 (default 0). Fee is floor(amount_minor * bps / 10000), calculated using
integer quotient/remainder arithmetic and checked 64-bit output. Capture posts
one payer debit, merchant credit for amount minus fee when nonzero, and a
platform credit when fee is nonzero in the same currency and transaction.
Zero-value entries are omitted. Fee accounts are stable per currency, start
at zero, and participate in reconciliation. Disabling fees affects future
captures only. There is no standalone admin fee debit endpoint.

## EXT-4: refunds

`POST /v1/payment-intents/{id}/refunds` accepts positive amount_minor and returns
an immutable REFUND transaction. Only the intent's merchant may refund a
CAPTURED/PARTIALLY_REFUNDED intent, to its original payer. Check cumulative
refunds <= captured amount and current merchant funds in the same write unit.
Fees are retained by the platform; a merchant must have enough funds to cover
the gross requested refund. Partial/full refunds transition to
PARTIALLY_REFUNDED/REFUNDED, preserve capture history, and record a transaction
link for every refund. GET on the same refunds path lists linked transaction IDs. Concurrent refunds cannot exceed the capture.

## Storage, providers and evidence

Keep the checksum of migration 0001 unchanged. An additive migration upgrades
payment workflow storage, including authorization expiry, capture fee, and
linked refunds, and preserves legacy rows. Domain/application code uses ports
under app/providers; SQLite details remain in its adapter. Financial operations
reuse the core's transaction/entry append path and committed event recording.
Webhook subscriptions, delivery workers and network effects are unchanged.

Tests must prove credential secrecy/revocation/rotation/isolation; feature-off
compatibility; migrated data; expiry using an injected clock; replay after
restart; competing holds/core debits; capture/refund rollback; cumulative
refund races; checked fee boundaries; and clean reconciliation. Use new
temporary SQLite databases and bounded futures. Every change retains the core
coverage gate and documents observed red/green results in its commit help.

PENDING-HUMAN: Record merchant ownership, authorization expiry and feature-off
reservation protection, fee rounding and retained-fee refunds in distilled notes.
