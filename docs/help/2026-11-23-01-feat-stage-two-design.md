# Stage 2 design and contracts

## 1. What changed

Added Stage 2 architecture/data model and six Mermaid diagrams, ten MADR ADRs, frozen OpenAPI with 501 route skeletons, SQLite migrations/ports, SQL constraint tests, four skills and CI. Financial services remain Day 3 work.

## 2. Why

Implements SE-2/3/4/6/7 and SK-2..5 design deliverables from SRS v1.1; closes technical TBD-1..3 without manufacturing human vault evidence.

## 3. How it works

BEGIN IMMEDIATE protects future ledger writes and replay state. The migration runner atomically applies numbered SQL and checks checksums. Immutable transaction/entry triggers and duplicate-ID guards enforce audit protection. Skills use read-only vault tooling and bounded local smoke steps.

## 4. How it was verified

Run make check, scripts/local_check.py, npm run check:diagrams, tools.check_docs and the brain/skill validators. Detailed observed outcomes, including remaining human/hosted-CI work, are in docs/testing/stage-2-results.md and docs/reports/day-2-r10.md.

## 5. Risks, edge cases, and what could break

The reconciliation endpoint is explicitly an empty design stub. Business endpoints return 501. Cross-row zero sums, checked financial arithmetic and merchant ownership require Day 3 implementations. Hosted CI has not been observed; citations and vault workflow reviews remain human-owned.

## 6. Rollback / how to revert safely

Revert this change as a unit before adopting its schema. Never drop ledger history to undo deployed financial records; migration and reversal semantics need a reviewed forward change once used.

## 7. Traceability row

| Requirement | Issue | PR | Test | Skill | Brain note |
| --- | --- | --- | --- | --- | --- |
| SE-2/3/4/6/7, FR-4 SQL, SK-2..5, TQ-2/5/7 | Issues to create: docs/design/dev-plan.md | Pending human PR | tests/providers/test_sqlite.py; tests/integration/test_contract.py; tests/unit/test_local_check.py | local-check, brain-ingest/refine/query | PENDING-HUMAN: Fill distilled evidence citations. |

## 8. Suggested owner and Conventional Commit message

Suggested owner B, reviewer C. Conventional Commit: feat(design): define stage two contracts and ledger infrastructure. One help file accompanies this changeset on the requested design_features branch. Human evidence, v1.2 extension reconciliation and hosted CI remain pending.
