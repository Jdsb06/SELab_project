# 0011. Merchant credentials and reserved payment funds

- Status: Technical implementation decision; independent human review pending
- Date: 2026-11-27
- Requirements: EXT-1 through EXT-4, NFR-2 through NFR-5, SE-6

## Context

The v1.2 amendment requires authorization to reserve funds. The older design
omitted holds and proposed returning raw keys through HTTP. The team directed
prerequisite implementation from f46785e under the amendment.

## Decision

Follow [the prerequisite contract](../design/merchant-prerequisites.md).
Provision and rotate operator-supplied random credentials locally; persist
digests and return metadata. Use owner-scoped services and one provider unit
for holds, full capture, fees and refunds. Hold expiry is 600 seconds in UTC.
All debits respect unexpired reservations through a generic provider port,
including while payment routes are disabled. Use integer basis-point fees
rounded down and retain fees on refund. Append captures and refunds through
the core financial recorder with balanced entries and committed events.

## Alternatives and consequences

Checking funds only at capture cannot satisfy reserved authorization. Moving
money at confirm would misrepresent an uncaptured payment in the ledger.
In-memory holds disappear at restart and do not coordinate CLI/server writes.
Persisted reservations and the writer transaction avoid these failures.
Automatic delivery and changes to ADR 0010 are outside this decision. Human
review must explain hold protection, rounding and gross-refund funding.

## Verification and evidence

Retain core FR suites. Add credential, migration, concurrency, rollback, expiry,
fee boundary, refund-limit and reconciliation tests on disposable databases.

## Brain evidence

[[resources/merchant-extension-boundaries]] ([credentials, holds and posting](../../brain/resources/merchant-extension-boundaries.md#credentials-holds-and-posting))
covers digest-only key storage, scoped access, hold expiry, capture fees,
rounding and merchant-funded refunds. [[resources/integer-minor-units]]
explains the integer representation used in the fee calculation.
Dayal's [session account](../../brain/projects/dayal-evidence-ai-session.md#merchant-and-dashboard-decisions-checked-against-sources)
records the browser run and its zero-fee limitation.
