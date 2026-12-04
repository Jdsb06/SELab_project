---
title: Integer Paise and Cents — Draft
type: research
created: 2026-12-04
requirements: [FR-1, TQ-6]
sources:
  - "../../docs/srs/Financial_Ledger_SRS_2.pdf, §2.7 (v1.1)"
  - "../../docs/adr/0003-minor-units.md"
  - "../../app/domain/ledger.py"
  - "../../frontend/src/money.ts"
  - "../../tests/unit/test_ledger_rules.py"
  - "../../tests/integration/test_day7_money.py"
---

# Integer Paise and Cents

> **Draft for Ayush’s review.** This AI-assisted draft is not a human-authored or team-reviewed Brain note. Please check the wording and sources before submitting it.

## Research question

How should the ledger represent INR and USD amounts so arithmetic stays exact and the currency scale is explicit?

## Decision and reasoning

Represent money in the smallest supported unit: paise for INR and cents for USD. The API accepts `amount_minor` as an integer, so ₹12.34 is `1234` paise and $12.34 is `1234` cents. Keep the currency beside the amount; equal minor-unit numbers in different currencies cannot be added together or converted by this ledger.

This avoids binary floating-point rounding in balances and postings. The accepted design uses checked signed 64-bit values, rejects booleans and floats as amounts, and does not perform FX or round values in the core money path. The browser can accept a decimal string for display input, parse its digits with `BigInt`, and send integer minor units; it should not convert the stored amount through a JavaScript `Number` when that could lose precision.

## Example

For an INR wallet, a transfer of ₹2.50 is `amount_minor: 250` with `currency: "INR"`. For a USD wallet, $2.50 is also `250`, but with `currency: "USD"`. The numeric fields match; the currencies make the values distinct.

## Project evidence and limits

- SRS v1.1 §2.7 and ADR 0003 set the paise/cents and integer representation decision.
- `Money` checks the exact Python integer type, supported currency, and signed 64-bit bounds. Transaction postings must use one currency and balance exactly.
- The ledger rule and Day 7 money integration tests exercise integer-only behavior and boundary cases. TQ-6 coverage also includes raw JSON, signed limits, rounding and display parsing.
- A planned or linked test is not itself proof of a passing run; use the current CI results for the tested revision.

## Related requirement, decision, and tests

- [FR-1 — wallet and money basics](https://github.com/Jdsb06/SELab_project/issues/1)
- [TQ-6 — money representation and boundary coverage](https://github.com/Jdsb06/SELab_project/issues/22)
- [ADR 0003 — integer minor units](../../docs/adr/0003-minor-units.md)
- [Ledger money rules](../../app/domain/ledger.py)
- [Money unit tests](../../tests/unit/test_ledger_rules.py)
- [Money integration tests](../../tests/integration/test_day7_money.py)

## Review questions

- Verify the cited SRS section and confirm the INR/USD scale is stated there.
- Decide whether the browser input discussion belongs here or in a separate UI note.
- After review, add a stable heading link from ADR 0003 and remove the draft label.
