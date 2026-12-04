# Requirements traceability

This matrix follows [SRS v1.1 Appendix B](srs/Financial_Ledger_SRS_2.pdf) and the
[additive amendment](srs/SRS-1.2-amendment.md). The issue column links each requirement. A Day 1 PR link identifies scaffold,
policy or other evidence. Planned entries describe intended evidence. The [closeout](reports/days-1-6-closeout.md) records current engineering and human acceptance work.
The [Day 7 audit](testing/day-7-traceability-gaps.md) checks test evidence for each of 33
requirements. The [final requirement coverage](testing/final-requirement-coverage.md)
records acceptance and human evidence for all 46 IDs.
See the [Day 3 traceability record](testing/day-3-traceability.md) for the core implementation and measured results.

## Core ledger

| Requirement | Issue | PR | Test | Skill | Brain note |
| --- | --- | --- | --- | --- | --- |
| FR-1 Users, wallets and recorded opening balance | [#1](https://github.com/Jdsb06/SELab_project/issues/1) | [#61](https://github.com/Jdsb06/SELab_project/pull/61) | [Wallet/seed workflow](../tests/e2e/test_wallet_workflows.py) | simulate-transfer | PENDING-HUMAN: Wallet ownership, minor units and test funding. |
| FR-2 Idempotent keyed transfer and replay | [#2](https://github.com/Jdsb06/SELab_project/issues/2) | [#61](https://github.com/Jdsb06/SELab_project/pull/61) | [Persistent replay](../tests/e2e/test_wallet_workflows.py), [Day 7 key matrix](../tests/integration/test_day7_matrices.py) | simulate-transfer | [Day 3 retry discussion](../brain/projects/day-3-ai-session.md#what-i-understood-about-retrying-a-transfer) |
| FR-3 Concurrent wallet writes | [#3](https://github.com/Jdsb06/SELab_project/issues/3) | [#61](https://github.com/Jdsb06/SELab_project/pull/61) | [Concurrent workloads](../tests/integration/test_concurrency.py), [measurement](testing/results/concurrency-day3-closeout-2026-11-24.md), [Day 7 mixed workload](../tests/integration/test_day7_stress.py) | simulate-transfer | [Team SQLite concurrency note](../brain/resources/sqlite-concurrency.md) |
| FR-4 Immutable history and once-only reversal | [#4](https://github.com/Jdsb06/SELab_project/issues/4) | [Day 3 closeout](https://github.com/Jdsb06/SELab_project/pulls?q=is%3Apr+head%3Afeat%2Fjdsb06-day3-completion) | [Reversals](../tests/integration/test_reversals.py), [Runtime history guards](../tests/providers/test_day7_integrity.py), [reversal matrix](../tests/integration/test_day7_matrices.py) | simulate-transfer | PENDING-HUMAN: Append-only history and safe reversal. |
| FR-5 Administrative reconciliation | [#5](https://github.com/Jdsb06/SELab_project/issues/5) | [Day 3 closeout](https://github.com/Jdsb06/SELab_project/pulls?q=is%3Apr+head%3Afeat%2Fjdsb06-day3-completion) | [Real reconciliation](../tests/integration/test_reconciliation.py), [Generated ledger invariants](../tests/integration/test_day7_stateful.py) | simulate-transfer | [Reconciliation draft — Dayal Gupta (BT2024167)](../brain/resources/reconciliation.md); [dated run log](../brain/log.md#dayal-evidence--refinement-query-and-validation). Author/peer confirmation pending. |

## Nonfunctional

| Requirement | Issue | PR | Test | Skill | Brain note |
| --- | --- | --- | --- | --- | --- |
| NFR-1 Correctness, bounded tests and measured workloads | [#6](https://github.com/Jdsb06/SELab_project/issues/6) | Planned | [Bounded workloads and report](../tests/integration/test_concurrency.py), [p95 budget](../tests/integration/test_day7_performance.py), [20-run stress report](testing/results/stress-2026-11-30.md) | local-check | PENDING-HUMAN: Concurrency workload and timing evidence. |
| NFR-2 Rollback, checked arithmetic and nonnegative wallets | [#7](https://github.com/Jdsb06/SELab_project/issues/7) | Planned | [Injected rollback and overflow](../tests/integration/test_atomic_transfer.py), [SQL faults and SIGKILL](../tests/integration/test_day7_recovery.py) | local-check | PENDING-HUMAN: Rollback fault injection and 64-bit boundary research. |
| NFR-3 Input validation, admin gating and secret handling | [#8](https://github.com/Jdsb06/SELab_project/issues/8) | [Day 1 evidence](https://github.com/Jdsb06/SELab_project/pulls?q=is%3Apr+head%3Aci%2Fsecurity-automation) | [API validation](../tests/security/test_core_api.py), [admin reconciliation](../tests/integration/test_reconciliation.py), [redaction](../tests/integration/test_merchant_closeout.py), [Credential checks and log redaction](../tests/security/test_day7_boundaries.py) | local-check | PENDING-HUMAN: Credential handling and security review. |
| NFR-4 Restart durability | [#9](https://github.com/Jdsb06/SELab_project/issues/9) | Planned | [Restart and replay](../tests/e2e/test_wallet_workflows.py), [SQLite reopen](../tests/providers/test_sqlite.py), [SIGKILL and durable replay](../tests/integration/test_day7_recovery.py), [restore drill](../tests/providers/test_day7_integrity.py) | local-check | PENDING-HUMAN: Restart durability and successful-key lifetime. |
| NFR-5 Provider boundaries and isolated testing | [#10](https://github.com/Jdsb06/SELab_project/issues/10) | [Day 1 evidence](https://github.com/Jdsb06/SELab_project/pulls?q=is%3Apr+head%3Aci%2Fpull-request-pipeline) | [Provider interfaces](../tests/unit/test_ports.py), [isolated transactions](../tests/providers/test_transactions.py) | local-check | PENDING-HUMAN: Provider isolation and disposable database lifecycle. |
| NFR-6 Reproducible local verification | [#11](https://github.com/Jdsb06/SELab_project/issues/11) | [Day 1 evidence](https://github.com/Jdsb06/SELab_project/pulls?q=is%3Apr+head%3Achore%2Frepo-scaffold) | [Local verification](../tests/unit/test_local_check.py), [read-only health](../tests/integration/test_health.py) | local-check | PENDING-HUMAN: Local build and read-only health verification. |

## Skills

| Requirement | Issue | PR | Test | Skill | Brain note |
| --- | --- | --- | --- | --- | --- |
| SK-1 Simulated transfer run | [#12](https://github.com/Jdsb06/SELab_project/issues/12) | [Day 3 closeout](https://github.com/Jdsb06/SELab_project/pulls?q=is%3Apr+head%3Afeat%2Fjdsb06-day3-completion) | [Live skill evaluations](../tests/integration/test_simulate_transfer.py) | simulate-transfer | PENDING-HUMAN: Transfer simulation inputs and expected checks. |
| SK-2 Local build and smoke run | [#13](https://github.com/Jdsb06/SELab_project/issues/13) | [#62](https://github.com/Jdsb06/SELab_project/pull/62), `b74d85a` | [Local verification test](../tests/unit/test_local_check.py) | local-check | [Stage 2 verification](../brain/projects/stage-2-review.md#results-of-local-verification) |
| SK-3 Human research ingestion | [#14](https://github.com/Jdsb06/SELab_project/issues/14) | [Day 1 evidence](https://github.com/Jdsb06/SELab_project/pulls?q=is%3Apr+head%3Afeat%2Fskill-brain-validators) | [Fixture preflight](../tests/unit/test_brain_workflow.py), [Stage 1 results](testing/stage-1-skill-evaluation.md) | brain-ingest | [PARA evidence draft](../brain/resources/para-evidence-conventions.md), [two ingest preflights](../brain/log.md#dayal-evidence--ingest-preflights), [Stage 1 status](testing/stage-1-skill-evaluation.md#4-december-2026--dayal-ingest-evidence-draft). Human completion pending. |
| SK-4 Human vault organization | [#15](https://github.com/Jdsb06/SELab_project/issues/15) | Planned | [Fixture preflight](../tests/unit/test_brain_workflow.py) | brain-refine | [PARA destinations and navigation](../brain/resources/para-evidence-conventions.md#where-our-evidence-belongs); [run log](../brain/log.md). Draft review pending. |
| SK-5 Evidence-backed vault query | [#16](https://github.com/Jdsb06/SELab_project/issues/16) | Planned | [Fixture preflight](../tests/unit/test_brain_workflow.py) | brain-query | [Evidence trail and uncertainty](../brain/resources/para-evidence-conventions.md#example-requirement-issue-note-adr-code-and-test). Draft review pending. |

## Testing and quality

| Requirement | Issue | PR | Test | Skill | Brain note |
| --- | --- | --- | --- | --- | --- |
| TQ-1 Accounting and idempotency unit tests | [#17](https://github.com/Jdsb06/SELab_project/issues/17) | Planned | [Exact accounting](../tests/unit/test_ledger_rules.py), [transfer fingerprint](../tests/unit/test_transfer_fingerprint.py) | local-check | PENDING-HUMAN: Accounting invariants and idempotency hashing. |
| TQ-2 Atomicity and rollback integration tests | [#18](https://github.com/Jdsb06/SELab_project/issues/18) | [Day 3 closeout](https://github.com/Jdsb06/SELab_project/pulls?q=is%3Apr+head%3Afeat%2Fjdsb06-day3-completion) | [Transfer rollback](../tests/integration/test_atomic_transfer.py), [seed](../tests/integration/test_seed.py), [reversal](../tests/integration/test_reversals.py) | local-check | PENDING-HUMAN: Rollback test design and failure injection. |
| TQ-3 FR-1 through FR-5 system tests | [#19](https://github.com/Jdsb06/SELab_project/issues/19) | [Day 3 closeout](https://github.com/Jdsb06/SELab_project/pulls?q=is%3Apr+head%3Afeat%2Fjdsb06-day3-completion) | [FR-1 through FR-5](../tests/e2e/test_wallet_workflows.py) | simulate-transfer | PENDING-HUMAN: End-to-end acceptance examples. |
| TQ-4 Negative and concurrency tests | [#20](https://github.com/Jdsb06/SELab_project/issues/20) | [Day 3 closeout](https://github.com/Jdsb06/SELab_project/pulls?q=is%3Apr+head%3Afeat%2Fjdsb06-day3-completion) | [Security](../tests/security/test_core_api.py), [concurrency](../tests/integration/test_concurrency.py), [reversal races](../tests/integration/test_reversals.py) | simulate-transfer | PENDING-HUMAN: Concurrent and invalid-input test cases. |
| TQ-5 Push CI with isolated test storage | [#21](https://github.com/Jdsb06/SELab_project/issues/21) | [Day 1 evidence](https://github.com/Jdsb06/SELab_project/pulls?q=is%3Apr+head%3Aci%2Fpull-request-pipeline) | [CI file isolation](../tests/integration/test_ci_isolation.py) | local-check | PENDING-HUMAN: CI isolation and status checks. |
| TQ-6 Exact integer money verification | [#22](https://github.com/Jdsb06/SELab_project/issues/22) | Planned | [Exact arithmetic](../tests/unit/test_ledger_rules.py), [integer fees](../tests/unit/test_capture_fees.py), [Raw JSON int64 cases](../tests/integration/test_day7_money.py), [browser BigInt cases](../frontend/src/money.test.ts) | local-check | PENDING-HUMAN: Exact paise and cent arithmetic. |
| TQ-7 Pre-submission skill evaluations | [#23](https://github.com/Jdsb06/SELab_project/issues/23) | [Day 3 closeout](https://github.com/Jdsb06/SELab_project/pulls?q=is%3Apr+head%3Afeat%2Fjdsb06-day3-completion) | [Simulation evaluations](../tests/integration/test_simulate_transfer.py), [Brain preflights](../tests/unit/test_brain_workflow.py), [Stage 3 results](testing/stage-3-results.md#skill-evaluation) | All 5 skills | PENDING-HUMAN: Skill prerequisite checks and run outcomes. |
| TQ-8 Retained tests and defect regressions | [#24](https://github.com/Jdsb06/SELab_project/issues/24) | [Day 3 closeout](https://github.com/Jdsb06/SELab_project/pulls?q=is%3Apr+head%3Afeat%2Fjdsb06-day3-completion) | [Migration compatibility regression](../tests/providers/test_sqlite.py), [defect log](testing/defect-log.md), [Day 7 retained regression](../tests/providers/test_day7_integrity.py) | local-check | PENDING-HUMAN: Red-green evidence and defect triage. |

## Engineering

| Requirement | Issue | PR | Test | Skill | Brain note |
| --- | --- | --- | --- | --- | --- |
| SE-1 Maintain requirements | [#25](https://github.com/Jdsb06/SELab_project/issues/25) | [Day 1 evidence](https://github.com/Jdsb06/SELab_project/pulls?q=is%3Apr+head%3Adocs%2Fstage1-governance) | Day 1 frozen SRS and amendment review | brain-query | PENDING-HUMAN: Requirements provenance and amendment scope. |
| SE-2 Architecture and design models | [#26](https://github.com/Jdsb06/SELab_project/issues/26) | Planned | Stage 2 UML and ER review planned | brain-query | PENDING-HUMAN: Architecture roles and ledger relationships. |
| SE-3 ADRs with distilled citations | [#27](https://github.com/Jdsb06/SELab_project/issues/27) | Planned | Stage 2 ADR review planned | brain-query | PENDING-HUMAN: Decision alternatives and acceptance evidence. |
| SE-4 Development plan and task breakdown | [#28](https://github.com/Jdsb06/SELab_project/issues/28) | Planned | Stage 2 plan review and issue tracking planned | brain-query | PENDING-HUMAN: Team sequencing and ownership. |
| SE-5 End-to-end traceability | [#29](https://github.com/Jdsb06/SELab_project/issues/29) | [Day 1 evidence](https://github.com/Jdsb06/SELab_project/pulls?q=is%3Apr+head%3Afeat%2Fhelp-file-system) | Day 1 matrix, help checker and PR review | brain-query | [PARA traceability example](../brain/resources/para-evidence-conventions.md#example-requirement-issue-note-adr-code-and-test), [Dayal handoff](reports/dayal-evidence-2026-12-04.md). Draft review pending. |
| SE-6 Persistence and external effect isolation | [#30](https://github.com/Jdsb06/SELab_project/issues/30) | [Day 1 evidence](https://github.com/Jdsb06/SELab_project/pulls?q=is%3Apr+head%3Achore%2Frepo-scaffold) | Day 1 package layout; provider contract tests planned | local-check | PENDING-HUMAN: Provider API and transaction ownership. |
| SE-7 User and API documentation | [#31](https://github.com/Jdsb06/SELab_project/issues/31) | [Day 1 evidence](https://github.com/Jdsb06/SELab_project/pulls?q=is%3Apr+head%3Achore%2Frepo-scaffold) | Day 1 health instructions; Stage 2 OpenAPI planned | local-check | PENDING-HUMAN: HTTP contracts and replay usage. |

## Second Brain

| Requirement | Issue | PR | Test | Skill | Brain note |
| --- | --- | --- | --- | --- | --- |
| SB-1 Links to notes and engineering evidence | [#32](https://github.com/Jdsb06/SELab_project/issues/32) | [Day 1 evidence](https://github.com/Jdsb06/SELab_project/pulls?q=is%3Apr+head%3Afeat%2Fskill-brain-validators) | Day 1 vault validator and fixture tests | brain-ingest | [PARA metadata and sources](../brain/resources/para-evidence-conventions.md#ingest-refine-and-query-evidence). Draft review pending. |
| SB-2 Human stage review notes | [#33](https://github.com/Jdsb06/SELab_project/issues/33) | Planned | Stage 1 human review note pending | brain-ingest | PENDING-HUMAN: What worked, failed and should change in Stage 1. |
| SB-3 Distilled note per ADR and skill | [#34](https://github.com/Jdsb06/SELab_project/issues/34) | [Day 1 evidence](https://github.com/Jdsb06/SELab_project/pulls?q=is%3Apr+head%3Afeat%2Fskill-brain-validators) | Day 1 skill citation validator; ADR checks planned | brain-query | [Reconciliation](../brain/resources/reconciliation.md), [PARA conventions](../brain/resources/para-evidence-conventions.md); [remaining ADR gaps and owners](reports/dayal-evidence-2026-12-04.md#human-tasks-and-unresolved-citations). |
| SB-4 Root agent instructions | [#35](https://github.com/Jdsb06/SELab_project/issues/35) | [Day 1 evidence](https://github.com/Jdsb06/SELab_project/pulls?q=is%3Apr+head%3Adocs%2Fstage1-governance) | Day 1 AGENTS.md review | brain-query | PENDING-HUMAN: Agent boundaries and team workflow. |
| SB-5 PR review for vault changes | [#36](https://github.com/Jdsb06/SELab_project/issues/36) | [Day 1 evidence](https://github.com/Jdsb06/SELab_project/pulls?q=is%3Apr+head%3Aci%2Fsecurity-automation) | Day 1 PR template and CODEOWNERS; hosted enforcement pending | brain-refine | PENDING-HUMAN: Human review and vault ownership. |
| SB-6 Visible note authorship by all members | [#37](https://github.com/Jdsb06/SELab_project/issues/37) | Planned | Stage 1 human vault PR history pending | brain-ingest | PENDING-HUMAN: Sourced notes authored across A, B, C and D. |

## Simulated extensions

| Requirement | Issue | PR | Test | Skill | Brain note |
| --- | --- | --- | --- | --- | --- |
| EXT-1 Merchant and hashed scoped keys | [#38](https://github.com/Jdsb06/SELab_project/issues/38) | [#71](https://github.com/Jdsb06/SELab_project/pull/71) | [Credential lifecycle and API isolation](../tests/integration/test_merchants.py), [HTTP acceptance](../tests/e2e/test_merchant_workflow.py) | local-check; [acceptance #75](https://github.com/Jdsb06/SELab_project/pull/75) | PENDING-HUMAN: Merchant isolation and key lifecycle. |
| EXT-2 Payment intents, authorization and capture | [#39](https://github.com/Jdsb06/SELab_project/issues/39) | [#72](https://github.com/Jdsb06/SELab_project/pull/72) | [Reserved authorization and capture](../tests/integration/test_payments.py), [HTTP acceptance](../tests/e2e/test_merchant_workflow.py) | local-check; [acceptance #75](https://github.com/Jdsb06/SELab_project/pull/75) | PENDING-HUMAN: Authorization holds and capture invariants. |
| EXT-3 Platform fees | [#40](https://github.com/Jdsb06/SELab_project/issues/40) | [#73](https://github.com/Jdsb06/SELab_project/pull/73) | [Exact int64 fee arithmetic](../tests/unit/test_capture_fees.py), [HTTP acceptance](../tests/e2e/test_merchant_workflow.py) | local-check; [acceptance #75](https://github.com/Jdsb06/SELab_project/pull/75) | PENDING-HUMAN: Integer fees and rounding policy. |
| EXT-4 Refunds | [#41](https://github.com/Jdsb06/SELab_project/issues/41) | [#74](https://github.com/Jdsb06/SELab_project/pull/74) | [Linked bounded refunds](../tests/integration/test_payments.py), [HTTP acceptance](../tests/e2e/test_merchant_workflow.py) | local-check; [acceptance #75](https://github.com/Jdsb06/SELab_project/pull/75) | PENDING-HUMAN: Refund limits and immutable correction history. |
| EXT-5 Simulated payouts | [#42](https://github.com/Jdsb06/SELab_project/issues/42) | `843ea7b` · closeout review pending | [Payout settlement and replay](../tests/integration/test_merchant_closeout.py) | local-check and simulate-transfer | PENDING-HUMAN: Simulated payout lifecycle and failure handling. |
| EXT-6 Events and signed webhooks | [#43](https://github.com/Jdsb06/SELab_project/issues/43) | `9a2890e` · closeout review pending | [Signing, retries and replay](../tests/integration/test_webhook_closeout.py), [HTTPS transport policy](../tests/unit/test_webhook_transport.py), [Lease recovery](../tests/integration/test_day7_recovery.py) | local-check | PENDING-HUMAN: Webhook signing, replay and delivery boundaries. |
| EXT-7 Pagination and statements | [#44](https://github.com/Jdsb06/SELab_project/issues/44) | `8307151` · closeout review pending | [Statements and running balances](../tests/integration/test_merchant_closeout.py) | local-check | PENDING-HUMAN: Stable pagination and statement evidence. |
| EXT-8 Observability and rate limits | [#45](https://github.com/Jdsb06/SELab_project/issues/45) | `61332f6` · closeout review pending | [Redaction and limits](../tests/integration/test_merchant_closeout.py) | local-check | PENDING-HUMAN: Observability redaction and rate-limit policy. |
| EXT-9 Merchant dashboard | [#104](https://github.com/Jdsb06/SELab_project/issues/104) | [#84](https://github.com/Jdsb06/SELab_project/pull/84), [#87](https://github.com/Jdsb06/SELab_project/pull/87), [#100](https://github.com/Jdsb06/SELab_project/pull/100) | [Browser workflow](../frontend/e2e/dashboard.spec.ts), [feature switch](../tests/integration/test_dashboard.py), [two rehearsal results](testing/dashboard-manual-acceptance.md) | local-check | [Dayal session draft](../brain/projects/dayal-evidence-ai-session.md); human acceptance and approved HTTPS receiver pending. |

## Merchant prerequisite implementation

The [prerequisite contract](design/merchant-prerequisites.md) and
[ADR 0011](adr/0011-merchant-authorization.md) govern EXT-1 through EXT-4.
Proposed branch ownership: A credentials, B authorization/capture, C fees,
D refunds. Issues #38 through #41 remain the tracking issues. Draft PRs #70 through #75 contain implementation and acceptance evidence;
independent review and merge are pending. EXT-5 through EXT-9 remain
separate scope.

PENDING-HUMAN: Record merchant ownership, authorization holds and expiry,
feature-off reservation protection, fee rounding, retained-fee refunds, and
independent review of the AI-assisted prerequisite implementation.

## EXT-9 dashboard

EXT-9 follows the [amendment](srs/SRS-1.2-amendment.md) and
[ADR 0013](adr/0013-dashboard-stack.md). Task branches separately track the
contract, scaffold, client, shell, wallets, ledger, payment/reconciliation panels,
acceptance tests, pipeline and user guide. The closeout connects payouts,
account history and webhook delivery to their new backend endpoints. See
[real browser acceptance](../frontend/e2e/dashboard.spec.ts). Suggested owners
rotate A/B/C/D.

[EXT-9 #104](https://github.com/Jdsb06/SELab_project/issues/104) tracks the [two AI-assisted browser rehearsals](testing/dashboard-manual-acceptance.md), dashboard implementation PRs and the remaining human acceptance. [Dayal’s session draft](../brain/projects/dayal-evidence-ai-session.md) connects the reviewed source decisions and results. Independent manual comprehension/keyboard feedback and approved HTTPS receiver evidence remain pending.
