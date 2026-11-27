# Data model

The executable source is `app/providers/sqlite/migrations/0001_initial.sql`.
Tables use STRICT typing and explicit NOT NULL identifiers. Signed 64-bit INTEGER
amounts are minor units (INR paise, USD cents). API and service limit to those two
currencies; the database admits uppercase three-letter codes for future migration.
The service permits no float inputs or cross-currency posting. SQLite stores only
integers here but can coerce exactly integral numeric values; API validation must
still reject all float inputs.

```mermaid
erDiagram
    users ||--o{ accounts : owns
    users ||--o{ api_keys : authenticates
    accounts ||--o{ entries : records
    transactions ||--|{ entries : contains
    transactions o|--o| transactions : reverses
    transactions o|--o{ idempotency_keys : replays
    transactions o|--o{ events : emits
    users ||--o{ webhook_endpoints : registers
    events ||--o{ webhook_deliveries : queues
    webhook_endpoints ||--o{ webhook_deliveries : receives
    accounts ||--o{ payment_intents : merchant
    transactions o|--o| payment_intents : captures
    users {
        text id PK
        text name
        text created_at
    }
    accounts {
        text id PK
        text user_id FK
        text kind
        text currency
        integer balance
        text created_at
    }
    transactions {
        text id PK
        text type
        text currency
        text reversal_of FK,UK
        text seed_account_id FK
        text created_at
    }
    entries {
        text id PK
        text txn_id FK
        text account_id FK
        text currency
        text direction
        integer amount_minor
    }
    idempotency_keys {
        text scope PK
        text key PK
        text request_hash
        text response_json
        text status
        integer status_code
        text txn_id FK
    }
    events {
        text id PK
        text txn_id FK
        text payload_json
    }
    webhook_deliveries {
        text id PK
        text event_id FK
        text endpoint_id FK
        integer attempts
        text status
        text lease_until
    }
```

## Tables and reasons

| Table | Purpose and constraints |
| --- | --- |
| users | Wallet owner identity, nonempty display name, UTC created_at; wallet creation can create an owner in the same unit. |
| accounts | USER_WALLET, SYSTEM_FUNDING, PLATFORM_FEE, MERCHANT, SETTLEMENT; currency, cached balance, created_at; wallet requires user FK; only SYSTEM_FUNDING may be negative. Multiple currency wallets per owner are allowed. |
| transactions | TRANSFER, SEED, REVERSAL, CAPTURE, REFUND, PAYOUT, FEE; immutable metadata with currency and timestamp; nullable UNIQUE reversal_of FK, only REVERSAL has it, cannot reference itself. |
| entries | Immutable debit/credit postings, positive amount_minor, transaction/account FKs; composite currency FKs prohibit mismatched account/transaction currency; index(account_id,txn_id) supports histories and scans. |
| idempotency_keys | Persistent composite PK(scope,key), SHA-256 request_hash, IN_FLIGHT/COMPLETED, exact response_json, HTTP status_code, optional txn FK. COMPLETED requires JSON and status; IN_FLIGHT has neither. Lifetime retention for successful keys. |
| api_keys | Admin or merchant role, unique one-way key_hash, owner FK for merchant, revocation timestamp; never persist or log raw keys. Admin environment key remains the core local-service credential. |
| events | Durable JSON event with transaction FK and created_at; event inserted in financial commit, independent of delivery result. |
| webhook_endpoints | Merchant owner FK, HTTPS URL, secret reference, enabled 0/1 and timestamp. URL/DNS safety is additionally checked by the service/transport. |
| webhook_deliveries | Event+endpoint unique pair; attempts 0..6, due time, lease and last HTTP status; PENDING/IN_FLIGHT/DELIVERED/DEAD. Index due deliveries. Mutable delivery state never changes ledger history. |
| payment_intents | Merchant/payer currency FKs, positive amount, captured/refunded totals with 0 <= refunded <= captured <= requested; mutable workflow status and unique capture transaction. Cross-field state transitions are service-owned. |
| schema_migrations | Numbered version PK, SHA-256 checksum and timestamp; migration runner prevents changed/unknown versions and applies pending batch atomically. |

## Database-enforced invariants

`CHECK(amount_minor > 0)` applies to entries/intents. STRICT INTEGER rejects fractional values that cannot be represented exactly
and overflow converted to REAL; service-side checked arithmetic must
reject values outside [-2^63, 2^63-1] before writing. Account CHECK is
`kind='SYSTEM_FUNDING' OR balance>=0`. FKs use default RESTRICT/NO ACTION,
foreign_keys ON on every connection, and no cascading ledger deletes. Primary
keys reject NULL. Enum CHECKs reject unsupported kinds/directions/states.
`UNIQUE(reversal_of)` permits many NULL originals but one reversal per original.
A partial UNIQUE index on seed_account_id WHERE type='SEED' enforces one opening
seed per wallet, including concurrent requests and after that seed is reversed.

Four BEFORE triggers on transactions/entries issue `SELECT RAISE(ABORT, ...)`
for UPDATE and DELETE, covering even no-op updates. Two BEFORE INSERT guards
also reject ledger identity, reversal or seed uniqueness collisions so INSERT OR REPLACE cannot bypass immutability
when SQLite recursive delete triggers are disabled. ABORT stops the statement;
the unit-of-work adapter must roll back the whole surrounding transaction after
any error. There is no administrative mutation bypass. Schema migrations must
never weaken these triggers for correction; append a reversal instead.

## Service-enforced invariants and transaction boundary

Only LedgerService updates balance and it does so with corresponding entry
insertion in the same BEGIN IMMEDIATE unit. A direct database owner can bypass
this ownership convention: SQL does not prove ledger sums or prevent arbitrary
account UPDATE. Reconciliation detects drift. Stage 3 tests must exercise this
boundary, checked addition, exactly two opposing transfer postings, full currency
zero sums, same-wallet rejection, reference eligibility and full rollback.
Do not imply trigger tests prove these future service rules.

Seed requires a USER_WALLET with zero balance and no entries, demo mode and
explicit seed enablement. Debit the same-currency SYSTEM_FUNDING account, credit
the wallet, record seed_account_id, update both balances and append events in one
unit. Reversal reads original entries under lock, permits TRANSFER/SEED only,
rejects reversals-of-reversals, checks all new debits for nonnegative balances,
and appends opposite entries once. A partly spent seed whose remaining balance
cannot cover its original amount must fail with no rows or balance changes.

Timestamps are UTC text, migration defaults CURRENT_TIMESTAMP. Day 3 Clock uses
an ISO-8601 UTC representation consistently. ID generation is opaque; clients
must not infer creation order from IDs. Pagination is stable by (created_at,id),
with an opaque cursor and capped page size 100. No TTL deletes of idempotency
rows or financial history are planned.

## Merchant prerequisite migrations

The [prerequisite contract](merchant-prerequisites.md) supersedes the older
payment state description above. Migration 0002 rebuilds payment_intents with
AUTHORIZED/EXPIRED states, UTC expires_at, and capture fee metadata, preserving
all existing rows and the created_at default. Live reservations are the amounts
of AUTHORIZED intents whose expiry is later than the supplied UTC clock.
Migration 0003 adds payment_refunds(intent_id, txn_id) with foreign keys and
update/delete/replace guards. The original migration checksum is unchanged.
