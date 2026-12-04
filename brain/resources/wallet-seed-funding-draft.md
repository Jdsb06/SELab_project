---
title: Wallet Creation and Seed Funding — Draft
type: research
created: 2026-12-04
requirements: [FR-1, TQ-3]
sources:
  - "../../docs/srs/Financial_Ledger_SRS_2.pdf, §§3.3 and 4.1 (v1.1)"
  - "../../README.md#run-the-full-core-workflow"
  - "../../docs/api/contract.md#demo-seed-cli"
  - "../../app/cli.py"
  - "../../tests/integration/test_seed.py"
  - "../../tests/e2e/test_wallet_workflows.py"
  - "../../docs/testing/stage-4-results.md"
---

# Wallet Creation and Seed Funding

> **Draft for Ayush’s review.** This AI-assisted draft is not a human-authored or team-reviewed Brain note. Please check the wording and sources before submitting it.

## Research question

How can a local demo start with a wallet that has funds without turning the seed mechanism into a general funding endpoint?

## Decision and reasoning

Wallet creation starts with a zero balance. The demo seed operation is a separate CLI action and is restricted to an initialized database under the system temporary directory, with both `LEDGER_ENV=demo` and `ALLOW_SEEDING=true`. It targets an existing wallet and accepts a positive integer amount in minor units. A new, unused wallet can be seeded once; a repeat attempt is rejected.

Keeping seed funding on the CLI and inside a disposable demo ledger makes setup convenient for local verification while limiting exposure in a running service. The operation writes a balanced seed transaction against the currency’s system funding account and the wallet in one protected transaction. If posting fails, the state is rolled back rather than leaving a partial credit.

## Example workflow

1. Create a fresh temporary database and start the API in demo mode with seeding explicitly enabled.
2. Create an INR wallet through `POST /v1/wallets`; it should start at zero.
3. Run `python -m app.cli seed --wallet <wallet-id> --amount 1000` from the same environment to add 1,000 paise.
4. Read the wallet and confirm the balance, then try a repeat seed only as a negative check. It should fail without changing the balance.

Use the README’s full workflow for exact commands and cleanup. Never point the seed CLI at production or a non-temporary database.

## Project evidence and limits

- The seed integration tests cover required demo settings, a temporary database path, invalid IDs and amounts, repeated funding, and rollback on an injected failure.
- The wallet workflow e2e tests exercise the broader wallet lifecycle.
- The Stage 4 results report a disposable run that created two wallets, seeded 1,000 paise, and rejected repeated seeding. That is historical reported evidence, not a claim that this note’s author repeated the walkthrough.
- Seed funding is a local verification aid, not a customer deposit, payment rail, or production funding path.

## Related requirement and tests

- [FR-1 — wallet ownership, currency, zero state and opening funds](https://github.com/Jdsb06/SELab_project/issues/1)
- [TQ-3 — core HTTP acceptance](https://github.com/Jdsb06/SELab_project/issues/19)
- [Seed integration tests](../../tests/integration/test_seed.py)
- [Wallet workflow e2e tests](../../tests/e2e/test_wallet_workflows.py)
- [Stage 4 rehearsal evidence](../../docs/testing/stage-4-results.md)

## Review questions

- Verify that the temporary-directory restriction and env flags match the current implementation.
- Add the exact environment and observed output only if you personally rerun the seed workflow.
- After review, remove the draft label and link the note from FR-1 or the seed CLI documentation.
