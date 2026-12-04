# 0003. Integer minor units

- Status: Accepted technical design
- Date: 2026-11-23
- Decision makers: A/B/C/D at Stage 2 review
- Requirements: Financial_Ledger_SRS_2.pdf v1.1; see context and linked design

## Context and problem statement

SRS §2.7 and TQ-6 mandate INR paise and USD cents without rounding. SQLite arithmetic can promote overflow to REAL.

## Decision drivers

Financial correctness, auditable history, deterministic testing and Stage 2 scope.

## Considered options

Binary float; decimal strings; signed 64-bit integer minor units.

## Decision outcome

Use positive strict integer API amounts <= 2^63-1; reject booleans and floats. Store INTEGER in STRICT tables. Currency is INR or USD at the API; no conversion. Domain checks every addition/subtraction for signed 64-bit range before persistence; balances of all non-funding accounts stay nonnegative.

## Consequences

Exact arithmetic is simple and auditable. Clients convert presentation amounts; currency scale is explicit and no rounding is hidden. Overflow is a validation/domain failure, never a database coercion. TBD-1 amount representation closed.

## Validation

See [architecture](../design/architecture.md), [data model](../design/data-model.md)
and [test plan](../testing/test-plan.md). Stage 2 validates schema/infrastructure;
Day 3 must prove the described financial behavior before marking its issues done.

## Brain evidence

[[resources/integer-minor-units]] ([integer paise and cents](../../brain/resources/integer-minor-units.md)) explains the choice of integer minor units, signed 64-bit bounds, and single-currency postings. [[resources/wallet-seed-funding]] ([wallet creation and seed funding](../../brain/resources/wallet-seed-funding.md)) shows how the decision applies to a 1,000-paise seed.
