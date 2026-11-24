# Development plan (SE-4)

The 23 November 2026 Stage 2 baseline delivers design, API contracts and SQLite infrastructure. Estimates are person-hours. The existing issue links were checked against the [live GitHub inventory](https://github.com/Jdsb06/SELab_project/issues) and the [requirements traceability matrix](https://github.com/Jdsb06/SELab_project/blob/65cae45bdf4a8598ede9d04e3a905085dd70f990/docs/traceability.md). The first issue in each row is the tracking point for that package. Related issues give its requirement and test coverage.

On 24 November 2026, the named owners were verified on the primary GitHub issues. Every implementation issue listed in the optional work table is assigned to its package owner. The reviewer column records the planned review rotation. Milestone leads coordinate the day's delivery and handoff. Work-package owners deliver the GitHub issues listed in their rows.

| Milestone | Exit evidence | Estimate | Lead / reviewer |
| --- | --- | --- | --- |
| Stage 1 / Day 1 | SRS baseline, health, tooling, human vault evidence | assumed merged | @Ayush-patel9 / @Jdsb06 |
| Stage 2 / Day 2 | Docs, ADRs, OpenAPI, SQL runner and constraints, skills, local checks, human review | 24h | @DayalGupta03 / @Ayush-patel9 |
| Stage 3 / Day 3 core | Ledger rules, idempotency, seed CLI, reversal and reconciliation passing FR suites | 28h | @Jdsb06 / @DayalGupta03 |
| Stage 3 follow-up | Concurrency and fault evidence, plus separately tracked optional extension work | 24h | @Jdsb06 / @KINGKK-007 |
| Stage 4 / Day 4 review | Live FR/skills, note-to-ADR-to-code-to-test walkthrough, release tag | 8h | @KINGKK-007 / @DayalGupta03 |

## Release 1.0 and stage workflow

The final LMS [SRS v1.1](https://github.com/Jdsb06/SELab_project/blob/65cae45bdf4a8598ede9d04e3a905085dd70f990/docs/srs/Financial_Ledger_SRS_2.pdf) governs release 1.0. FR-1 covers wallet creation and retrieval plus recorded demo funding, FR-2 keyed transfers and replay, FR-3 concurrent balance updates, FR-4 immutable history and one linked reversal, and FR-5 admin reconciliation. The public local-demo core routes and admin reconciliation credential follow v1.1. Release 1.0 acceptance runs with extensions disabled.

| Work item | GitHub issues | Requirements | Acceptance | Estimate | Owner / reviewer | Planned tests and evidence |
| --- | --- | --- | --- | --- | --- | --- |
| D2-DESIGN review decisions | [#26](https://github.com/Jdsb06/SELab_project/issues/26), [#27](https://github.com/Jdsb06/SELab_project/issues/27), [#28](https://github.com/Jdsb06/SELab_project/issues/28) | SE-2–SE-4, TBD-1–TBD-3 | Review architecture, ADR citations, and the implementation plan. Confirm the proposed EXT scope separately. | 4h | @Jdsb06 / @Ayush-patel9 | Mermaid and contract validation, brain-query and brain-refine |
| D3-LEDGER atomic posting | [#3](https://github.com/Jdsb06/SELab_project/issues/3), [#7](https://github.com/Jdsb06/SELab_project/issues/7), [#10](https://github.com/Jdsb06/SELab_project/issues/10), [#17](https://github.com/Jdsb06/SELab_project/issues/17), [#18](https://github.com/Jdsb06/SELab_project/issues/18), [#22](https://github.com/Jdsb06/SELab_project/issues/22) | FR-1, FR-3, NFR-2, NFR-5, TQ-1, TQ-2, TQ-6 | Use checked int64 arithmetic and one unit of work to enforce balanced posting and nonnegative wallets. Cover empty wallets and seed entries. | 8h | @Ayush-patel9 / @DayalGupta03 | `tests/unit/test_ledger_rules.py`, `tests/integration/test_ledger.py`, simulate-transfer |
| D3-IDEMP persistent replay | [#2](https://github.com/Jdsb06/SELab_project/issues/2), [#9](https://github.com/Jdsb06/SELab_project/issues/9) | FR-2, NFR-4 | Canonical hash, exact replay, changed-payload conflict, restart and same-key race. | 5h | @DayalGupta03 / @KINGKK-007 | `tests/unit/test_hashing.py`, `tests/integration/test_idempotency.py`, simulate-transfer |
| D3-SEED demo CLI | [#1](https://github.com/Jdsb06/SELab_project/issues/1), [#4](https://github.com/Jdsb06/SELab_project/issues/4) | FR-1, FR-4 | Implement the gated demo launcher using the ledger service. Require an unused wallet and reject repeat or concurrent funding. | 3h | @KINGKK-007 / @Jdsb06 | `tests/integration/test_seed.py`, simulate-transfer |
| D3-REVERSAL compensation | [#4](https://github.com/Jdsb06/SELab_project/issues/4), [#18](https://github.com/Jdsb06/SELab_project/issues/18), [#20](https://github.com/Jdsb06/SELab_project/issues/20) | FR-4 | Append one full compensation. Reject a partly spent seed when funds are insufficient, and roll back safely on failure. | 4h | @Jdsb06 / @Ayush-patel9 | `tests/integration/test_reversals.py`, simulate-transfer |
| D3-RECONCILE real snapshot | [#5](https://github.com/Jdsb06/SELab_project/issues/5), [#8](https://github.com/Jdsb06/SELab_project/issues/8) | FR-5 | Replace the empty stub with a consistent read snapshot. Report debit/credit totals and wallet drift. Return an error if the scan fails. | 4h | @Ayush-patel9 / @Jdsb06 | `tests/integration/test_reconciliation.py`, local-check |
| D3-API implement adapters | [#58](https://github.com/Jdsb06/SELab_project/issues/58), [#19](https://github.com/Jdsb06/SELab_project/issues/19), [#8](https://github.com/Jdsb06/SELab_project/issues/8), [#31](https://github.com/Jdsb06/SELab_project/issues/31) | SE-7, NFR-3, TQ-3, TQ-4 | Wire the core FR services through the HTTP contract. Verify statuses, request IDs, input validation, admin authentication, and redaction. | 4h | @DayalGupta03 / @Ayush-patel9 | `tests/e2e/test_wallet_workflows.py`, `tests/security/test_api.py`, local-check |
| D3-QUALITY concurrency evidence | [#20](https://github.com/Jdsb06/SELab_project/issues/20), [#6](https://github.com/Jdsb06/SELab_project/issues/6), [#17](https://github.com/Jdsb06/SELab_project/issues/17), [#18](https://github.com/Jdsb06/SELab_project/issues/18), [#19](https://github.com/Jdsb06/SELab_project/issues/19), [#21](https://github.com/Jdsb06/SELab_project/issues/21), [#22](https://github.com/Jdsb06/SELab_project/issues/22), [#23](https://github.com/Jdsb06/SELab_project/issues/23), [#24](https://github.com/Jdsb06/SELab_project/issues/24) | TQ-1–TQ-8, NFR-1 | Run bounded workloads, rollback faults, restart checks, and skill evaluations. Record regressions and use isolated databases in CI. | 4h | @DayalGupta03 / @Ayush-patel9 | `tests/integration/test_concurrency.py`, all skills |
| D4-REVIEW release walkthrough | [#59](https://github.com/Jdsb06/SELab_project/issues/59), [#33](https://github.com/Jdsb06/SELab_project/issues/33), [#29](https://github.com/Jdsb06/SELab_project/issues/29), [#34](https://github.com/Jdsb06/SELab_project/issues/34), [#36](https://github.com/Jdsb06/SELab_project/issues/36), [#37](https://github.com/Jdsb06/SELab_project/issues/37) | SB-2, SB-3, SB-5, SB-6, SE-5 | Record human review, attach issue/PR/test evidence, and demonstrate the core release and skills. | 8h | @KINGKK-007 / @DayalGupta03 | `docs/testing/stage-4-results.md` (planned), brain-query |

Atomic posting comes before financial adapters, seed and reversal. Demo acceptance needs real reconciliation and an end-to-end run of FR-1 through FR-5. D3-API tracks HTTP adapter integration with the existing FR service issues. D4-REVIEW tracks the live release walkthrough and evidence, alongside the existing stage note and traceability issues.

## Optional merchant extensions

The [SRS v1.2 amendment](https://github.com/Jdsb06/SELab_project/blob/65cae45bdf4a8598ede9d04e3a905085dd70f990/docs/srs/SRS-1.2-amendment.md) adds simulated merchant workflows behind a startup switch that defaults to off. With the extension disabled, its routes, jobs and external delivery stay inactive, and core reconciliation still includes committed history. Before implementing the optional work, reconcile the [Stage 2 proposed routes](../api/contract.md#proposed-ext-inventory) with the amendment.

| Work item | GitHub issues | Amendment requirements | Acceptance | Estimate | Owner / reviewer | Planned tests and evidence |
| --- | --- | --- | --- | --- | --- | --- |
| D3-PAYMENTS intent module | [#39](https://github.com/Jdsb06/SELab_project/issues/39), [#41](https://github.com/Jdsb06/SELab_project/issues/41) | EXT-2, EXT-4 | Verify idempotent intents, authorization holds and expiry, one capture, and cumulative refund bounds. Reconcile cancellation and state transitions against the amendment. | 8h | @KINGKK-007 / @DayalGupta03 | `tests/integration/test_payments.py`, local-check |
| D3-MERCHANT fee and payout | [#38](https://github.com/Jdsb06/SELab_project/issues/38), [#40](https://github.com/Jdsb06/SELab_project/issues/40), [#42](https://github.com/Jdsb06/SELab_project/issues/42) | EXT-1, EXT-3, EXT-5 | Provision scoped keys locally, expose only metadata, and verify revocation and ownership. Post any fee with capture and provide inspectable payout state. | 5h | @Jdsb06 / @KINGKK-007 | `tests/integration/test_merchants.py`, local-check |
| D3-OUTBOX signed deliveries | [#43](https://github.com/Jdsb06/SELab_project/issues/43) | EXT-6 | Persist events with financial writes. Verify lease and bounded retry behaviour, signing, destination validation and stable-ID deduplication. | 7h | @Ayush-patel9 / @Jdsb06 | `tests/integration/test_outbox.py`, `tests/security/test_webhooks.py`, local-check |

| Amendment issue | Stage 2 draft and what needs alignment |
| --- | --- |
| EXT-1 [#38](https://github.com/Jdsb06/SELab_project/issues/38) · Merchant credentials | Draft EXT-2 proposes admin key endpoints. Specify approved local provisioning and rotation, metadata-only API responses, scoped authentication and revocation. |
| EXT-2 [#39](https://github.com/Jdsb06/SELab_project/issues/39) · Authorize and capture | Draft EXT-3 proposes intent creation, read, capture and cancel. Add authorization holds and expiry, and confirm the single-capture rules. |
| EXT-3 [#40](https://github.com/Jdsb06/SELab_project/issues/40) · Capture fees | Draft EXT-6 proposes a separate admin fee action. Specify fees and rounding in minor units and post fee entries atomically with capture. |
| EXT-4 [#41](https://github.com/Jdsb06/SELab_project/issues/41) · Refunds | Draft EXT-4 proposes the refund endpoint. Keep refunds linked and idempotent, and test their cumulative limit under concurrent requests. |
| EXT-5 [#42](https://github.com/Jdsb06/SELab_project/issues/42) · Payouts | Draft EXT-5 proposes payout creation. Specify inspectable status and linked ledger effects. |
| EXT-6 [#43](https://github.com/Jdsb06/SELab_project/issues/43) · Events and webhooks | Draft EXT-7 proposes events and webhook subscriptions. Confirm delivery semantics, stable IDs and merchant isolation. |
| EXT-7 [#44](https://github.com/Jdsb06/SELab_project/issues/44) · Pagination and statements | Add merchant-scoped record lists and date-range statements. Draft EXT-1 proposes a public wallet history endpoint, which is outside the v1.1 baseline and needs a separate scope decision. |
| EXT-8 [#45](https://github.com/Jdsb06/SELab_project/issues/45) · Observability and limits | Document structured, redacted logs and metrics, and enforce request limits without a financial state change on rejection. |

Persistent idempotency is a prerequisite for extension mutations. Payment and merchant work precedes the full outbox integration. The amendment’s statements and rate-limit issues remain separately tracked optional follow-up.

## Risks and review

- Use file-backed SQLite for bounded single-writer contention measurements. Pair service-level ledger checks with fault-injected rollback and independent reconciliation.
- Run the contract drift gate, record resolved dependencies for demos, and attach local or hosted results to the exact commit being reviewed.
- Keep delivery retries bounded and use stable event IDs, destination validation and transport tests for the optional outbox.
- Keep a reviewed PR, relevant regression tests, and one help file per commit for completed work. Record distilled ADR and skill citations and add issue-to-PR-to-test links as results come in. [Stage 2 results](../testing/stage-2-results.md)
