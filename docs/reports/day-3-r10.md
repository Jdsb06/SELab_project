# R10 — Day 3 core build

- **Date** 24 November 2026, Asia/Kolkata
- **Lead** Jashandeep Singh Bedi (Jdsb06)
- **Branch** `feat/jdsb06-day3-core`

## Scope and delivery

FR-1 wallet creation and reads, FR-2 durable keyed transfers, FR-3 concurrent
balance updates, and the disposable seed CLI are implemented. The API migrates
the configured SQLite database at startup. The public financial write routes
use the Stage 2 DTOs with strict integer amounts and request IDs. FR-4
reversals and FR-5 reconciliation remain follow-up work. The admin smoke
endpoint still returns the Stage 2 empty-state fixture. Release 1.0 continues to
follow LMS SRS v1.1. [API contract](../api/contract.md) · [Traceability](../testing/day-3-traceability.md)

Day 3 is stacked on [Stage 2 evidence PR #60](https://github.com/Jdsb06/SELab_project/pull/60)
because its branch contains the design and evidence prerequisites. Review the
Day 3 changes against the evidence branch. Land Stage 2 in `main` first, then
update and retarget Day 3 against `main`. Check the resulting diff again.

| Commit | Outcome |
| --- | --- |
| `06e45ac` | Money, postings, conservation, overflow, property tests, and the domain AST guard |
| `e663821` | Shared SQLite write unit, wallets, seed, keyed transfers, problem responses, and regression tests |
| Day 3 documentation commit | Curl quickstart, measured concurrency, traceability, and this handoff |

## Money, locking, and replay

Every amount uses integer minor units. The domain checks arithmetic against the
signed 64-bit bounds and verifies each transaction's debit and credit totals.
SQLite's `BEGIN IMMEDIATE` acquires the writer before any balance reads or key
claims. Lock acquisition has one 5000 ms budget, including retries. The service
commits the postings, balances, event, and completed key on the same connection.
A failed request rolls back its claim. Replays return the stored response
verbatim, and a changed payload returns 409. Inspect a persistent
`IN_FLIGHT` row before any operator action. [ADR 0002](../adr/0002-sqlite-wal.md)
· [ADR 0004](../adr/0004-idempotency.md)

## Observed verification

| Check | Result |
| --- | --- |
| Strict TDD | The initial domain and provider tests failed on missing behavior. The first HTTP workflow expected wallet 201 and observed the Stage 2 501. The implementation made those tests pass. |
| `make check` | 165 passed. Ruff, strict mypy, and the AST float guard passed. Total branch-aware coverage was **95.18%**. |
| Coverage on changed executable code | **96.59%** using coverage.py JSON and the diff against the Stage 2 base. Covered 532 of 546 statements and 92 of 100 branch arcs. |
| `make build` and `python scripts/local_check.py` | Wheel build, 165 tests, server startup, and authenticated empty smoke fetch passed. |
| Curl demonstration | Two wallet creates returned 201. Seed added 1000 paise. Transfer and replay returned 201 with identical bodies. Final balances were 750 and 250 paise. |
| `python -m scripts.run_concurrency` | Four workloads passed in both thread and process modes. Competing debits committed five transfers, and eight identical retries produced one transfer. [Measured report](../testing/results/concurrency-2026-11-24.md) |
| Strict vault and skill checks | Both passed using Python 3.12.13. |
| Hosted CI | See the jobs for the Day 3 branch and draft PR. [GitHub Actions](https://github.com/Jdsb06/SELab_project/actions?query=branch%3Afeat%2Fjdsb06-day3-core) |

Local runs used Ubuntu 26.04.1, Python 3.12.13, and SQLite 3.51.2. Pytest
reported one existing Starlette test-client deprecation warning.

## Human handoff

- [ ] Review the Day 3 code, the OpenAPI diff, and the verification evidence.
  Check independent approval and fresh hosted CI after retargeting onto `main`.
- [ ] After merge, link the PR and verified evidence to the relevant issues.
  Close FR-1, FR-2, FR-3 and the adapter issue once the team confirms their
  acceptance criteria. Leave FR-4, FR-5 and broader test items open while
  their remaining criteria are in progress.
- [ ] Write the Day 3 `ai-session` note in the vault. Codex drafted the
  implementation, tests, documentation, and verification report, and ran the
  local checks. Record what Jdsb06 personally reviewed and reproduced.
- [ ] Prepare the Stage 3 review with observed results, tradeoffs, and
  pending work. Ask each member to explain the lock, key claim, payload hash,
  rollback and lost-response replay from request to commit.

## Release 1.0 core closeout

The remaining FR-4 lookup and reversal routes and FR-5 real reconciliation are
implemented. No schema rewrite was needed. The app records one compensating
transaction and retains the original. Reconciliation reads all committed
postings from one read-only snapshot and reports drift without repairing it.

| Commit | Outcome |
| --- | --- |
| `70a9b8b` | Non-root Docker SQLite directory and a wallet write/read smoke regression |
| `e1d9f58` | Immutable transaction lookup, once-only reversal, atomic key/replay behavior |
| `77bb08d` | Admin reconciliation over real committed data and end-to-end FR-1 through FR-5 evidence |
| `95001ac` | Live simulate-transfer, skill evaluations, seed rollback and same-key reversal race checks |

The closeout suite passed 184 tests with 95.65% overall and 97.21% changed-code
coverage. The real curl walkthrough, local-check, skill simulation, OpenAPI and
strict validators passed. Eight measured concurrency workloads passed again.
The initial Docker failure is recorded with its regression. [Stage 3 results
and human procedure](../testing/stage-3-results.md) · [Defect log](../testing/defect-log.md)

The remaining human tasks are independent approval and merge, personal vault
evidence and the Stage 3 review, issue closeout after verification, and the
handoff to Kanav. Optional merchant work stays on the v1.2 backlog.
