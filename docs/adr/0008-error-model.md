# 0008. RFC 7807-style problem responses

- Status: Accepted technical design; human evidence pending
- Date: 2026-11-23
- Decision makers: A/B/C/D at Stage 2 review
- Requirements: Financial_Ledger_SRS_2.pdf v1.1; see context and linked design

## Context and problem statement

SRS §3.3/NFR-3 require consistent readable errors and no partial changes. Framework validation errors can leak submitted inputs.

## Decision drivers

Financial correctness, auditable history, deterministic testing and Stage 2 scope.

## Considered options

Ad hoc detail strings; problem+json with stable codes; status-only errors.

## Decision outcome

Use application/problem+json with type/title/status/detail/instance and code/request_id. Map 400 malformed, 401 missing/invalid key, 403 ownership denial, 404 missing resource, 409 business/key conflict, 422 field/currency validation, 500 internal or failed reconciliation scan, 503 lock timeout. Document Retry-After only for transient contention/in_flight. Error handlers redact inputs and SQL. Design-stage stubs use 501 not_implemented; real domain mappings come on Day 3.

## Consequences

Clients distinguish safe retries from domain rejection. No error response proves a commit failed if the connection was lost after commit; retry the same key to resolve uncertainty. Tests must verify runtime codes/content-type match the contract, including default framework errors. TBD-1 error schema closed.

## Validation

See [architecture](../design/architecture.md), [data model](../design/data-model.md)
and [test plan](../testing/test-plan.md). Stage 2 validates schema/infrastructure;
Day 3 must prove the described financial behavior before marking its issues done.

## Brain evidence

[[resources/transfer-idempotency]] ([transfer retry behavior](../../brain/resources/transfer-idempotency.md)) distinguishes the 409 key conflict from the retryable 503 writer timeout.

PENDING-HUMAN: Distill the common problem response, redaction, and error mappings beyond transfer retries.

[[resources/reconciliation]] ([scan errors and admin gating](../../brain/resources/reconciliation.md#how-drift-is-reported)) covers redacted `reconciliation_failed` responses, 401 authentication rejection, and the distinction between a completed mismatch report and an incomplete scan. Broader response-schema mappings still need the separate source review above.
