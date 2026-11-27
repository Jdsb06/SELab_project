# SRS v1.2 amendment

Team Bhole Chature · 22 November 2026 · Additive scope for later implementation

## Scope and baseline

The frozen [SRS v1.1](Financial_Ledger_SRS_2.pdf), dated 10 November 2026, defines
the core release. The project brief and the AI-Assisted SDLC workflow remain
applicable. This amendment adds simulated merchant capabilities. Core routes,
credentials, request and response behavior, and FR-1 through FR-5 acceptance
criteria stay governed by v1.1.

The extension layer shall be disabled by default and independently switchable
at startup. Its routes, jobs, and external delivery shall be inactive when
disabled. Core tests shall pass with the extension layer disabled. Disabling
shall preserve previously committed history and core reconciliation behavior.
All persistence and delivery effects shall use interfaces under
`app/providers/`.

Money is a checked signed 64-bit integer in minor units. Supported currencies
are INR and USD. Operations stay within one currency and use UTC timestamps
and opaque prefixed IDs. A test wallet may receive its initial simulated funds
only through the v1.1 disposable-database seed command. External payment
networks, bank integrations, FX, public funding routes and production deployment
are outside this amendment.

## Requirements and acceptance

| ID | Requirement | Acceptance evidence |
| --- | --- | --- |
| EXT-1 | The extension shall provision simulated merchants and support scoped merchant credentials. Operators shall provision and rotate keys through an approved local workflow. Persist key hashes and expose only key metadata in API responses. Revocation shall block later authentication. | Tests for valid, invalid, cross-merchant, rotated and revoked credentials. Review the persisted representation and responses for exposed key material. |
| EXT-2 | A merchant shall create an idempotent payment intent, authorize an eligible amount and capture an authorized amount once. Authorization shall reserve simulated funds against competing use. Capture shall write balanced entries atomically and reject invalid transitions, currency mismatch and over-capture. | Test replay, changed-payload reuse, competing claims, invalid transitions and rollback. Verify one settlement and conserved value. |
| EXT-3 | A capture may include a configured platform fee. The extension shall use checked integer calculations and post fee entries in the capture transaction. A fee shall stay within the captured amount and use its currency. | Test exact fee calculations, rounding boundaries, disabled fees, cap violations and rollback. Reconcile captures with fees. |
| EXT-4 | A merchant shall refund a captured payment through new linked entries. Refunds shall be idempotent and cumulative refunds shall never exceed the captured amount. | Test partial and full refunds, concurrent attempts, replay and account balances. Verify the capture remains retrievable. |
| EXT-5 | A merchant shall request an idempotent simulated payout against available merchant funds in the same currency. Payout status and corresponding ledger effects shall be inspectable. | Test insufficient funds, cross-currency rejection, replay, failure, and complete simulated settlement. |
| EXT-6 | The extension shall record events from committed operations and deliver signed webhook messages for configured subscriptions. The delivery contract shall support bounded retries and stable event IDs for deduplication. Signing key material shall stay out of logs and responses. | Test signature verification, duplicate delivery, bounded retry, committed-event consistency and merchant isolation using a test receiver. |
| EXT-7 | A merchant shall list extension records through bounded pagination and obtain statements scoped to that merchant and currency. Statements shall reflect committed history and identify their date range. | Test stable pagination at ties, invalid cursors, access boundaries, and statement totals against ledger evidence. |
| EXT-8 | Extension operations shall emit structured observability data and enforce documented request limits. Rejected requests shall preserve financial state. Metrics and logs shall redact credentials and sensitive payloads. | Test correlation, redaction, rate-limit boundaries and unchanged state on rejection. |

## Design and change control

Before implementing an EXT requirement, record its API contract, persistence
effects, failure and retry semantics, feature switch behavior, and provider
boundary in the Stage 2 design or its follow-up. This includes key provisioning,
authorization expiry, monetary fee calculation and rounding, refund and payout
state transitions, webhook signing and retry policy, cursor semantics, and rate
limit configuration. Link issue, PR, tests, skill, and distilled research in the
traceability matrix.

PENDING-HUMAN: Distill the extension boundary, simulated payment state changes, and feature-off compatibility decisions.

EXT-9 and the Merchant Dashboard are reserved for the Day 6 amendment.

The [EXT-1 through EXT-4 prerequisite contract](../design/merchant-prerequisites.md)
records the 27 November implementation decisions and supersedes the older
no-holds draft. Authorization reserves funds without moving ledger balances;
capture and refund remain balanced atomic ledger operations. ADR 0010 remains
in force. EXT-9 is not implemented by this prerequisite work.

## EXT-9: merchant dashboard

The optional dashboard lives in frontend/ and is served by FastAPI at /app.
EXT_DASHBOARD defaults to false; false returns 404 for /app and all assets
without changing the core API. Enable only with a built static bundle. Core
financial semantics, credentials and disposable CLI-only funding are unchanged.

Required pages: wallets and balances; transfer correctness demonstrations;
ledger lookup, paginated history and running statements; reconciliation;
payment intents, merchant balance, payouts and webhook delivery inspection.
Operations use documented endpoints only. Unavailable backend capabilities
must be identified explicitly and block their acceptance, never simulated as
successful operations. Reconciliation errors must never render a pass.

The shell provides keyboard-accessible navigation, labelled controls, visible
focus, loading/empty/error states, theme selection and an unreachable-backend
banner. Target WCAG AA contrast and zero serious/critical axe violations.
Admin and merchant keys remain in memory only. Amounts use strings/BigInt;
reject input exceeding Number.MAX_SAFE_INTEGER before JSON serialization.
Transfer demonstrations retain the submitted payload and idempotency key for
exact replay and changed-payload rejection. Concurrent requests use independent
keys and display both actual outcomes. There is no deposit action: funding is
a copyable read-only hint for the disposable seed CLI.

Static responses require a no-inline-script CSP and security headers. Frontend
CI checks formatting/lint, strict types, unit coverage >=85%, generated OpenAPI
type drift, bundle budget, dependency audit and Chromium/Firefox accessibility
and real-backend e2e tests. Documentation includes annotated screenshots and
terminal seed instructions. Dashboard enable/disable tests retain core checks.
