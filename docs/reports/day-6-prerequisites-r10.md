# Day 6 prerequisite handoff (R10)

27 November 2026 · Team Bhole Chature · Baseline f46785e

## Built scope and authorization

The team directed EXT-1 through EXT-4 prerequisite implementation from current
main, using v1.2 authorization holds, and explicitly waived reading the missing
project brief/workflow PDFs for this work. SRS v1.1, the amendment, AGENTS.md,
and ADR 0010 remain in force. The implemented scope is merchant credentials,
reserved authorization, full capture, optional integer fees, and linked partial
and full refunds. The dashboard and EXT-5 through EXT-8 are still separate work;
the original full Day 6 dashboard definition of done is not met by this handoff.

The [merchant guide](../user-guide-merchants.md) provides a terminal demo and
local credential lifecycle commands. The [design](../design/merchant-prerequisites.md)
and [ADR 0011](../adr/0011-merchant-authorization.md) document the decisions.
All persistence uses provider interfaces. No brain files were written.

## Commits, owners and review order

| Branch | Commit | Suggested owner | PR |
| --- | --- | --- | --- |
| docs/merchant-prerequisites | d9d403f docs(merchant): define credential and authorization prerequisites | A | [#70](https://github.com/Jdsb06/SELab_project/pull/70) -> main |
| feat/merchant-credentials | c7c911c feat(merchant): provision and authenticate scoped credentials | A | [#71](https://github.com/Jdsb06/SELab_project/pull/71) -> #70 branch |
| feat/payment-authorization | 4f36bb9 feat(payments): reserve authorizations and capture atomically | B | [#72](https://github.com/Jdsb06/SELab_project/pull/72) -> #71 branch |
| feat/capture-fees | da47b31 feat(payments): post checked platform fees with capture | C | [#73](https://github.com/Jdsb06/SELab_project/pull/73) -> #72 branch |
| feat/payment-refunds | c3b5737 feat(payments): append bounded idempotent refunds | D | [#74](https://github.com/Jdsb06/SELab_project/pull/74) -> #73 branch |
| test/merchant-acceptance | 16ed93a test(merchant): verify real HTTP and restart acceptance | B | [#75](https://github.com/Jdsb06/SELab_project/pull/75) -> #74 branch |
| docs/merchant-handoff | This documentation commit: docs(merchant): publish guide and prerequisite handoff | C | [Handoff PR](https://github.com/Jdsb06/SELab_project/pulls?q=is%3Apr+head%3Adocs%2Fmerchant-handoff) -> #75 branch |

Each commit adds exactly one numbered eight-section help file and updates its
index. Proposed ownership is A=2, B=2, C=2, D=1; actual authorship is the configured
operator, without impersonating teammates. Review and merge dependencies in
order, preserving individual commits and their help evidence. After a parent
lands in main, retarget the child PR to main before its final review. All PRs
are drafts pending independent human review; no code was merged automatically.
See [the PR bodies and commands](merchant-prerequisites-prs.md).

## Verification and CI expectations

| Command | Observed result |
| --- | --- |
| make check | 236 tests passed; 96.71% branch-aware coverage against the unchanged 90% gate; Ruff and strict mypy passed. |
| make build | financial_ledger-0.1.0-py3-none-any.whl built successfully. |
| .venv/bin/python -m pytest tests/e2e/test_merchant_workflow.py tests/integration/test_payments.py -q | 16 passed, including the real HTTP workflow; 3.08 seconds in the observed run. |
| .venv/bin/python -m tools.validate_skills --strict | Exit 0. |
| .venv/bin/python -m tools.validate_brain --strict | Exit 0; human-owned vault unchanged. |
| .venv/bin/python skills/simulate-transfer/scripts/run.py | PASS; 1000 opening units conserved as 550/450; debits=credits=1450. |
| .venv/bin/python skills/local-check/scripts/run.py | PASS build, all 236 tests, server startup and authenticated reconciliation fetch. |
| .venv/bin/python -m pip_audit --local --skip-editable | No known vulnerabilities found; local editable project appropriately skipped. |
| /tmp/ledger-gitleaks/gitleaks git --log-opts=origin/main..HEAD --redact | Gitleaks 8.30.0 scanned the new commit range: no leaks. Download checksum verified. |
| .venv/bin/python -m tools.check_help --revision origin/main..HEAD | One complete help file in every new non-merge commit. |
| .venv/bin/python -m tools.commitlint --revision origin/main..HEAD | Exit 0 for Conventional Commit subjects. |
| .venv/bin/python -m tools.check_docs and -m tools.new_help --check-index | Documentation links and help index validated before final commit. |

Workload evidence: macOS, Python 3.12.5, isolated file-backed SQLite/WAL. The
real HTTP test uses a fresh database, three bounded uvicorn lifecycles, two
concurrent 300-unit transfers against 400 available units, one capture with a
15-unit fee, an 85-unit refund and exact replay across restart. One competing
transfer commits; the other is rejected. Reconciliation reports 1985 units on
each side. Readiness is bounded at 10 seconds, HTTP requests at 5 seconds,
future waits at 10 seconds and server shutdown at 3 seconds per attempt.

The original migration checksum is unchanged. A migration-default regression
was reproduced and fixed with a retained test. Hosted lint also caught an
unformatted Python block in the draft user guide; it was formatted and the
unreviewed documentation commit replaced before final checks. See the
[defect log](../testing/defect-log.md). No threshold was lowered and no test
was skipped or marked xfail. The new financial implementations were preceded
by failing tests recorded in their help files.

Hosted push CI passed on the initial five revisions, including Docker build
and image smoke. PR and handoff checks must also be green on their final heads.
The existing CI jobs cover lint, types, tests/coverage, secrets, dependency
audit, skill/brain validation, help/index, commit subjects, Docker/image smoke,
and contract/diagrams/documentation/local-check evidence. No workflow changed.
Local Docker validation was unavailable because the daemon socket was absent;
the hosted job is the Docker evidence. CodeQL is skipped under the existing
workflow conditions and is not claimed as an executed scan.

## Requirement coverage

| Requirements | Evidence and status |
| --- | --- |
| FR-1–FR-5 | Existing core suites and simulations remain green with extensions off. Live reserved funds are also protected against core transfer/reversal debits. |
| EXT-1 | Provision, digest authentication, metadata-only HTTP, rotation/revocation, isolation, CLI secrecy and feature-off tests implemented; human review pending. |
| EXT-2 | Persisted 600-second holds, expiry, cancel, full capture, replay/restart, competing authorizations, core debit protection and injected rollback tests implemented. |
| EXT-3 | Configured 0..10000 basis-point fees, exact quotient/remainder arithmetic, property tests across int64 range, atomic entries and rollback implemented. |
| EXT-4 | Original-payer partial/full refunds, immutable transaction links, gross-funds checks, cumulative race limits and exact replay implemented. |
| NFR-1–NFR-6 | Bounded workload, checked arithmetic, rollback, credential isolation, restart replay, provider ports and reproducible guide/tests support prerequisite scope. |
| TQ-1–TQ-6, TQ-8 | Unit/property, integration, HTTP acceptance, negative/concurrency and retained migration regression evidence added. |
| TQ-7, SK-1, SK-2 | Core skill runners and strict validators passed; human evaluation/logging remains required. No new merchant skill is claimed. |
| SE-1–SE-7 | Contract, ADR, API snapshot, traceability, provider boundaries, guide and review stack updated; human citations and approvals pending. |
| SB-1–SB-6 | Human-owned notes, evidence and review obligations remain with the team. |
| EXT-5–EXT-9 | Payouts, delivery, listings/statements, rate limiting and dashboard remain unimplemented. |

## Human TODOs

- Independently review the seven PRs, confirm required branch protections and
  status contexts, mark reviewed PRs ready, and merge the stack in order. Link
  issues #38 through #41 to accepted final evidence before closing them.
- PENDING-HUMAN: Distill the prerequisite contract and merchant ownership decisions.
- PENDING-HUMAN: Distill credential lifecycle and metadata-only provisioning choices.
- PENDING-HUMAN: Distill authorization/capture, 600-second expiry and feature-off reservation protection.
- PENDING-HUMAN: Distill checked fee rounding, 100% fee behavior and retained-fee refunds.
- PENDING-HUMAN: Distill linked refund limits, rollback and concurrency evidence.
- PENDING-HUMAN: Record the real HTTP/restart acceptance run and its bounded workload.
- PENDING-HUMAN: Record this significant AI session, the explicit document-reading waiver,
  independent review and walkthrough of the guide/handoff. Resolve ADR 0011's
  pending citations through human-authored vault changes and log skill runs.
- Have each member rehearse credential rotation, why confirmation does not
  move ledger balances, how holds protect competing debits, exact replay,
  capture fees and gross-funding requirements for refunds.
- Keep webhook ADR 0010 in force. Decide EXT-5 through EXT-8 scheduling and
  open/approve EXT-9 dashboard issues/amendment before dashboard implementation.

## Risks and next-session assumptions

Authorization holds last 600 seconds and remain effective even with payment
routes disabled. Fee rounding is downward; platform fees are retained during
refunds. Only full capture is supported. An insufficiently funded merchant
cannot refund the gross capture until it has sufficient other captured funds.
All behavior is local simulation; no external network or delivery worker is
implemented. Preserve backups and use forward migrations; older binaries reject
unknown newer migration metadata. No deposit route or direct balance funding
was added. The user's existing untracked root SRS PDF was left untouched.

The next session should start from the reviewed, merged stack or the explicit
handoff branch, not assume that draft work is already on main. EXT-1 through
EXT-4 are implemented here; EXT-5 through EXT-8 and the complete EXT-9 dashboard
still need their separately authorized work and acceptance evidence.
