# Stage 2 architecture

Baseline: Financial_Ledger_SRS_2.pdf, version 1.1, §§2-6 and Appendix C.
Design date: 23 November 2026. Stage 2 delivers contracts, schema and infrastructure;
all financial HTTP operations are 501 skeletons. The reconciliation response is an
explicit `stage=design-stub` empty-state fixture, not a real scan. Day 3 replaces it.

## Boundaries and dependency direction

API adapters validate DTOs, authenticate admin/merchant requests and map errors.
Application services own use cases and transaction scopes. The domain owns balanced
entries, sufficient funds, currency, reversal eligibility and checked arithmetic;
it depends only on provider ports. The SQLite adapter implements those ports.
No SQL, HTTP or wall-clock calls belong in ledger rules. A request-scoped unit of
work supplies the same connection to repository, idempotency and outbox adapters.
Clock and IdGenerator are injected for deterministic tests.

```mermaid
flowchart LR
    Client --> API[FastAPI adapters]
    CLI[Local seed CLI] --> Services[Application services]
    API --> Services
    Services --> Domain[Domain ledger rules]
    Domain --> Ports[Provider interfaces]
    Services --> Ports
    Ports --> SQLite[SQLite adapter]
    SQLite --> DB[(SQLite WAL)]
    Extensions[Explicit extension registry] --> Services
    Services --> Outbox[EventOutbox port]
    Outbox --> DB
    Worker[Outbox worker] --> DB
    Worker --> Transport[WebhookTransport port]
    Transport --> Merchant[Merchant HTTPS endpoint]
```

## Protected unit of work

For every financial write: validate syntax first, open `BEGIN IMMEDIATE`, claim
idempotency, read accounts, validate rules, calculate balances using checked signed
64-bit arithmetic, insert transaction/entries, update balances, append event and
delivery rows, store the response, commit once. Failure rolls back everything.
No network calls or sleeps occur while holding the writer lock. Triggers block
UPDATE/DELETE of ledger history even through direct SQL. Only the ledger service
may change `accounts.balance`, in the same unit as matching entries; SQLite has
no per-service SQL permissions, so this ownership rule is an adapter/service
invariant tested in Day 3, not a database security boundary. SQL cannot enforce
cross-row zero sums at a deferred commit boundary; the service must enforce them.

Reconciliation uses a read transaction on one connection to hold a consistent WAL
snapshot, checks every transaction/currency and every wallet including zero-entry
wallets, and reports discrepancies without repair. Scan failure is 500, never a
successful report. A read must not upgrade into a write. Migrations take their own
exclusive writer slot before workers start; all pending files and version rows are
one atomic batch. WAL permits readers alongside the single writer, not parallel writers.

## Transfer, replay and same-key contention

```mermaid
sequenceDiagram
    participant A as Client A
    participant B as Client B
    participant S as Transfer service
    participant D as SQLite
    A->>S: POST transfer, key K, payload P
    S->>D: BEGIN IMMEDIATE
    S->>D: Find or claim scope and K with hash P
    alt completed with matching hash
        D-->>S: Stored status and response
        S->>D: COMMIT read-only replay
        S-->>A: Exact stored response, no new event
    else same key with different hash
        S->>D: ROLLBACK
        S-->>A: 409 idempotency_conflict
    else new key
        B->>S: Concurrent K and P
        S->>D: B BEGIN IMMEDIATE waits, at most 5 seconds
        S->>D: A validates funds and appends balanced entries
        S->>D: A updates balances, event and completed response
        S->>D: A COMMIT
        S-->>A: 201 stored result
        alt B acquires lock before timeout
            S->>D: B reads completed K and hash
            D-->>S: Original result
            S->>D: B COMMIT
            S-->>B: Original 201 result
        else B lock wait expires
            S-->>B: 503 database_busy, Retry-After 1
            Note over B,D: Retry same key, an old committed claim is 409 in_flight
        end
    end
```

`IN_FLIGHT` is inserted and completed in one database transaction: it is not
normally visible to another connection. A crash releases the lock and rolls it
back. Do not implement a separately committed reservation with a stale-key TTL.
An unexpected persistent IN_FLIGHT row is 409 `in_flight` with Retry-After 1 and
requires operator diagnosis; never steal it or execute the transfer again.
Hash SHA-256 over validated canonical JSON (sorted keys, compact separators,
UTF-8, explicit currency/amount/IDs and operation/version). Scope includes route,
principal (or `public` for SRS wallet routes), and resource ID where applicable.
Store successful response JSON, status and transaction ID for ledger lifetime;
replay after commit or restart without generating IDs/events. Reject changed
payload reuse. Roll back claims on validation/domain errors; never cache 5xx.

## State machines

```mermaid
stateDiagram-v2
    [*] --> Validating
    Validating --> Rejected: invalid input
    Validating --> InTransaction: writer lock acquired
    InTransaction --> RolledBack: failure before commit
    InTransaction --> Committed: balanced writes and stored response
    Committed --> Committed: replay leaves history unchanged
    Committed --> Reversed: append one linked compensation
    Rejected --> [*]
    RolledBack --> [*]
    Reversed --> [*]
```

`Reversed` is derived by querying `reversal_of`; the original transaction has no
mutable status column. Reversals only apply to TRANSFER or SEED originals, exactly
once, with opposite entries and unchanged amounts/currency. Every debited
non-system account must cover its debit. Reversing a partly spent seed fails
atomically. A replenished wallet can reverse if it currently covers the full seed.

```mermaid
stateDiagram-v2
    [*] --> CREATED
    CREATED --> CAPTURED: full capture once
    CREATED --> CANCELLED: cancel before capture
    CAPTURED --> PARTIALLY_REFUNDED: refund below captured total
    CAPTURED --> REFUNDED: refund full captured amount
    PARTIALLY_REFUNDED --> PARTIALLY_REFUNDED: additional partial refund
    PARTIALLY_REFUNDED --> REFUNDED: cumulative refund equals capture
    REFUNDED --> [*]
    CANCELLED --> [*]
```

An intent is mutable workflow state; its CAPTURE/REFUND transactions remain
immutable. The older state diagram above is superseded by the v1.2 authorization
hold requirement and [the prerequisite contract](merchant-prerequisites.md).
Confirm reserves funds before full capture; cancellation or expiry releases the
reservation. Refunds check cumulative total and available merchant funds in the
same unit of work. Core FR-1 through FR-5 remain governed by v1.1.

## Errors, configuration and observability

Problem responses use `application/problem+json`, RFC 7807-style fields `type`,
`title`, `status`, `detail`, `instance` plus stable `code` and `request_id`.
400 invalid syntax; 401 absent/invalid credentials; 403 wrong merchant ownership;
404 missing resource; 409 insufficient_funds/already_reversed/idempotency_conflict/
in_flight; 422 invalid fields, self-transfer or currency mismatch; 500 scan/internal
failure; 503 bounded lock contention. Do not leak SQL, secrets or validation input.
503/in_flight clients retry with original key, at most three retries with delays
0.1/0.2/0.4 seconds in tests. No automatic retry for domain failures.

Python 3.12, FastAPI/Pydantic, uvicorn, stdlib sqlite3; dependency ranges are in
pyproject.toml. `LEDGER_DATABASE` defaults to `ledger.sqlite`, `LEDGER_ADMIN_KEY`
has no default and fails closed, `LEDGER_ENV=demo` plus `ALLOW_SEEDING=true` gates
fixture funding. `LEDGER_EXTENSIONS` is an explicit comma-separated allowlist;
unknown names fail startup. WAL, foreign_keys ON, busy_timeout 5000 ms on every
connection; durability target is synchronous FULL. Validate config once at startup
in Day 3. Stage 2 only reads admin key for the empty stub and connection settings
for the migration runner. Never check credentials into source.

Day 3 logging is structured JSON to stderr: UTC time, level, request ID, operation,
status, latency and transaction ID after commit; log contention and delivery attempt
counts. Exclude auth headers, key hashes, webhook secrets and bodies. Generate
request IDs at the server boundary, and keep untrusted headers out of log keys.
Metrics/reporting capture workload, timeout and environment per NFR-1.

## Extensions and outbox

`app/extensions` will contain explicitly registered modules exposing name, version,
router, service factory and migration dependencies. The composition root loads
only configured known modules; no arbitrary import path from HTTP/environment.
Core never imports extension business rules. Extensions use the same domain ports
and unit of work; they cannot write balances directly. Startup rejects duplicate
route/name or unsupported interface versions. Payment, merchant API-key, fee,
payout and webhook modules are Day 3+ implementations; no discovery executes today.

Outbox events and intended deliveries commit with ledger effects. A worker claims
a short lease in a database unit, commits, sends outside the unit, then records
result. Delivery is at least once with stable event ID, never exactly once. Sign
`timestamp + '.' + raw_body` with HMAC-SHA256; send X-Webhook-Id,
X-Webhook-Timestamp and X-Webhook-Signature (`v1=hex`). Receiver checks timestamp
within 300 seconds, constant-time signature and deduplicates event ID. Retry up
to six total attempts with delays 1/2/4/8/16 seconds and a 3-second HTTP timeout;
lease 10 seconds, then reclaim after crash; dead-letter after exhaustion. Enforce
HTTPS, deny loopback/private/link-local destinations including DNS re-resolution,
no redirects, bounded payload/response sizes. Secrets are references to external
configuration, not plaintext in delivery rows. Never claim live HMAC behavior today.

## Local and Docker deployment

```mermaid
flowchart TB
    subgraph Local[Local development]
        HTTP[Client on loopback] --> U[uvicorn single process]
        Seed[seed-wallet CLI] --> LDB[(Disposable SQLite file)]
        U --> LDB
    end
    subgraph Docker[Docker design target]
        Host[Host loopback port 8000] --> Container[API container non-root]
        Container --> Volume[(Persistent local volume)]
        Worker[Optional outbox worker container] --> Volume
        Env[Environment secrets] --> Container
        Env --> Worker
    end
```

Use one host filesystem volume for database, `-wal` and `-shm`; never NFS or an
isolated database file mount. Backup with SQLite backup API/checkpoint procedure,
not a live file copy. Day 3 Dockerfile/launcher runs migrations before API/worker;
no production infrastructure is in scope. Health only proves process liveness.
Readiness will verify schema/config without performing a financial write.

## Closed TBDs

TBD-1 CLOSED: ADR-0001/0003/0008, README and docs/api/contract.md choose runtime,
DTOs, opaque ID syntax and X-Admin-Key config. TBD-2 CLOSED: ADR-0002/0005/0006,
data model and seed launcher design choose locks, immutability and funding gates.
TBD-3 CLOSED: docs/testing/test-plan.md and local-check choose test commands,
fixtures, bounded deadlines, CI results schema and skill evidence. Human citations
remain PENDING-HUMAN; the technical decisions themselves are closed.
