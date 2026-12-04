# 0009. Explicit extension modules

- Status: Accepted technical design; human evidence pending
- Date: 2026-11-23
- Decision makers: A/B/C/D at Stage 2 review
- Requirements: Financial_Ledger_SRS_2.pdf v1.1; see context and linked design

## Context and problem statement

The task requests payment, merchant and webhook extensions while the SRS core stays small and locally usable without end-user authentication.

## Decision drivers

Financial correctness, auditable history, deterministic testing and Stage 2 scope.

## Considered options

All behavior in the core; arbitrary dynamic import plugins; explicit allowlisted versioned modules.

## Decision outcome

Use an allowlisted registry at the composition root with name/version/router/service factory/migration dependencies. Enable known modules with LEDGER_EXTENSIONS, reject unknown or conflicting registrations. Extensions depend on core ports and cannot write balances independently. Merchant API-key auth and ownership apply to extension routes; public core wallet/transfer routes retain SRS behavior. Payment intents support full capture once and bounded cumulative partial refunds, cancellation before capture only. No extension activation logic is implemented in Stage 2.

## Consequences

Optional scope stays explicit and testable. Module versions and migrations require compatibility review; no untrusted code is loaded from client input. docs/api/contract.md labels the proposed EXT route inventory because the supplied SRS contains no EXT IDs.

## Validation

See [architecture](../design/architecture.md), [data model](../design/data-model.md)
and [test plan](../testing/test-plan.md). Stage 2 validates schema/infrastructure;
Day 3 must prove the described financial behavior before marking its issues done.

## Brain evidence

[[resources/merchant-extension-boundaries]] ([activation and feature boundaries](../../brain/resources/merchant-extension-boundaries.md))
covers the startup allowlist, service wiring, feature gating and preservation
of committed balances and active holds. [[resources/local-setup-health]]
records the extensions-disabled core setup.
