# Development plan (SE-4)

23 November 2026 baseline: Day 1 assumed merged; Stage 2 is contracts/design and
SQL infrastructure. Estimates are person-hours, not elapsed guarantees. A/B/C/D
are rotation labels; humans assign names in the review note. No remote issues or
PRs were created by this change. Issue keys below are titles to create, not fake
GitHub issue numbers. Add real issue/PR/test/skill/brain links as work proceeds.

| Milestone | Exit evidence | Estimate | Lead / reviewer |
| --- | --- | --- | --- |
| Stage 1 / Day 1 | SRS baseline, health, tooling, human vault evidence | assumed merged | A / B |
| Stage 2 / Day 2 | Docs, ADRs, OpenAPI, SQL runner/constraints, skills v1, green local checks, human review | 24h | B / C |
| Stage 3 / Day 3 core | Ledger rules, idempotency, seed CLI, reversal and reconciliation passing FR suites | 28h | C / D |
| Stage 3 follow-up | Extension behavior, outbox worker, security and fault/concurrency evidence | 24h | D / A |
| Stage 4 review | Live FR/skills, note-to-ADR-to-code-to-test walkthrough, release tag | 8h | A / D |

## Issues to create and acceptance boundaries

| Issue title/key | Requirement | Concrete task / acceptance | Estimate | Owner / reviewer | Target tests | Skill / evidence |
| --- | --- | --- | --- | --- | --- | --- |
| D2-DESIGN review decisions | SE-2/3/4, TBD-1..3 | Review docs/ADRs, fill citations, approve explicit EXT scope | 4h | B / C | Mermaid and contract validation | brain-query/refine; PENDING-HUMAN |
| D3-LEDGER atomic posting | FR-1/3, NFR-2/5, TQ-1/2/6 | Pure rule calculations, checked int64, shared unit, balanced seed, zero wallets | 8h | C / D | tests/unit/test_ledger_rules.py; tests/integration/test_ledger.py | simulate-transfer (Stage 3); PENDING-HUMAN |
| D3-IDEMP persistent replay | FR-2, NFR-4 | Canonical hash, exact successful replay, changed-payload conflict, restart and same-key race | 5h | D / A | tests/unit/test_hashing.py; tests/integration/test_idempotency.py | simulate-transfer; PENDING-HUMAN |
| D3-SEED demo CLI | FR-1/4 | Implement documented launcher, gates, unused-wallet and duplicate checks | 3h | A / B | tests/integration/test_seed.py | simulate-transfer; PENDING-HUMAN |
| D3-REVERSAL compensation | FR-4 | Full compensation once; partly-spent seed rejection and race-safe rollback | 4h | B / C | tests/integration/test_reversals.py | simulate-transfer; PENDING-HUMAN |
| D3-RECONCILE real snapshot | FR-5 | Replace empty stub, debit/credit totals and wallet drift; scan failure errors | 4h | C / B | tests/integration/test_reconciliation.py | local-check; PENDING-HUMAN |
| D3-API implement adapters | SE-7, NFR-3, TQ-3/4 | Implement contract statuses, request IDs, public core, secure admin/merchant ownership | 4h | D / C | tests/e2e/test_wallet_workflows.py; tests/security/test_api.py | local-check; PENDING-HUMAN |
| D3-PAYMENTS intent module | EXT-3/4 | Full capture, cancel and cumulative refunds under ledger lock | 8h | A / D | tests/integration/test_payments.py | local-check; PENDING-HUMAN |
| D3-MERCHANT fee and payout | EXT-2/5/6 | Hashed keys, revoke/ownership, paired fee/payout postings | 5h | B / A | tests/integration/test_merchants.py | local-check; PENDING-HUMAN |
| D3-OUTBOX signed deliveries | EXT-7 | Lease/retry worker, HMAC, destination validation, duplicate handling | 7h | C / B | tests/integration/test_outbox.py; tests/security/test_webhooks.py | local-check; PENDING-HUMAN |
| D3-QUALITY concurrency evidence | TQ-1..8, NFR-1 | Bounded workloads, rollback faults, restart, regression log, skill evals | 4h | D / C | tests/integration/test_concurrency.py | all skills; PENDING-HUMAN |
| D4-REVIEW release walkthrough | SB-2/3/5/6, SE-5 | Human note, real issue/PR links, rotated review, final release demonstration | 8h | A / D | docs/testing/stage-4-results.md (future) | brain-query; PENDING-HUMAN |

Dependencies: atomic posting precedes financial adapters, seed and reversal;
canonical idempotency precedes all extension mutations; reconciliation replaces
stub before claiming a real demo; payments/merchant precede outbox integration.
Every completed issue needs one reviewed PR, appropriate regression tests and one
help file per commit. Maintain Conventional Commits on short-lived `codex/` or
team feature branches; no direct main merge, release only after human review.
Rotation changes the lead every milestone and reviewers across the issue table.

## Risks and handling

SQLite single-writer contention: bounded busy timeout and file-backed workload
measurements, correctness before throughput. Cross-row SQL limitations: domain
zero-sum checks plus fault-injected rollback and independent reconciliation.
Scope growth from extensions: core FR gates first; confirm proposed EXT inventory
at Stage 2 review. Missing human vault evidence: do not fabricate citations or
notes; human brain-refine/query runs and strict validation gate stage submission.
Dependency drift: retain contract diff gate and record resolved versions for demos.
Outbox duplicate delivery/SSRF: at-least-once protocol, stable IDs, transport policy
and security tests before enabling. Test runner time budget: current local-check
allows 120 seconds each for build/tests; adjust explicitly when measured workload
evidence justifies it rather than hiding hangs with unlimited retries.

Human TODOs: open these issues and fill real IDs; run brain-refine/brain-query;
write Stage 2 review/AI-session notes and brain/log.md entries; replace every
PENDING-HUMAN ADR/skill citation with reviewed, distilled evidence. Technical TBDs
are closed in architecture.md; these evidence tasks remain visibly open.
