# Testing strategy and CI evidence

Source: SRS v1.1 §6.2. Stage 2 checks contracts, migration infrastructure, SQL
constraints and skill tooling only; service behavior below is planned for Day 3.
Do not count 501 skeletons as FR success. Default validators allow missing human
notes as warnings; strict mode must pass before human stage submission.

| Requirement | Existing Stage 2 evidence | Day 3 planned evidence |
| --- | --- | --- |
| TQ-1 calculations/assertions/hash | SQL positive amount/balance checks in tests/providers/test_sqlite.py | tests/unit/test_ledger_rules.py and test_hashing.py: pure debit/credit, sum/currency, canonical SHA-256 |
| TQ-2 DB atomicity/rollback | test_batch_failure_rolls_back_ddl_and_metadata; trigger tests | tests/integration/test_ledger.py, test_seed.py, test_reversals.py: fail after each write before commit |
| TQ-3 all FR e2e | health/stub and 501 contract checks only | tests/e2e/test_wallet_workflows.py: create/read, seed via CLI, transfer/replay, reverse, reconciliation |
| TQ-4 negatives/concurrency | direct SQL rejection matrix and API strict amount validation | tests/integration/test_concurrency.py, test_reversals.py, test_idempotency.py: races, insufficient funds, partly-spent seed |
| TQ-5 every push isolated DB | .github/workflows/ci.yml; in-memory or tmp_path fixtures | every push/PR runs full isolated suite; no developer DB |
| TQ-6 exact minor units | STRICT SQL rejects fractions; API rejects float/bool/overflow | test_ledger_rules.py: integer properties and 2^63 boundaries with no float conversions |
| TQ-7 stage skill evals | tests/unit/test_local_check.py, test_brain_workflow.py; skill eval cases | human execution logs plus results file each stage |
| TQ-8 maintained regression suite | all existing Day 1 tests retained; SQL/contract/local-check regressions | each significant defect gets issue, minimal failing regression, fix and reference in defect log |
| Security / NFR-3 | tests/integration/test_contract.py: admin denial, invalid money; SQL FK/CHECK tests | tests/security/test_api.py: every field, malformed IDs, header limits, injection, ownership/revocation, no secrets in errors/logs; test_webhooks.py: HMAC/replay/SSRF |

## Stage 3 execution

The closeout adds a complete [FR-1 through FR-5 workflow](../../tests/e2e/test_wallet_workflows.py),
[reversal failure and race checks](../../tests/integration/test_reversals.py), and
[read-snapshot reconciliation checks](../../tests/integration/test_reconciliation.py).
Review the [observed Stage 3 results](stage-3-results.md) and maintain the
[defect log](defect-log.md) alongside the regression tests.

## Fixtures and oracles

Use in-memory SQLite for SQL invariants, fresh `tmp_path` file DB with WAL for
parallel/restart behavior. Every connection sets foreign_keys ON. Inject frozen
Clock, deterministic ID sequence and fake outbox/transport. Seed funds through
LedgerService in integration tests; raw SQL is allowed only for schema enforcement
and deliberately corrupted reconciliation fixtures. Independent oracle computes
per-transaction debit/credit sums and every wallet's credit-minus-debit balance;
compare cached balances and original/reversal links. Include empty database,
zero-entry wallets, both currencies, system negative funding and partly-spent seed.

Fault injection points: after transaction row, first entry, both entries, first
balance update, event, response storage, and immediately before commit. Assert all
four FR-2 persistent artifacts plus events/deliveries roll back. Restore failure
hooks and prove same-key retry succeeds. Reopen DB to verify durable replay and
migration metadata. Introduce deliberate unbalanced rows with raw SQL only in a
reconciliation test and require affected IDs/amounts; inject scan failure and
require an error. No service is implemented merely to make a Stage 2 test pass.

## Bounded concurrency workloads (NFR-1)

Day 3 uses independent connections, a start barrier, deterministic inputs and
ThreadPoolExecutor max_workers=8. Run each workload once in CI, plus a repeatable
manual stress mode. Workload barrier timeout 5s, per future 15s, batch deadline
45s; no unbounded joins. SQLite busy timeout 5s; retry only 503/in_flight, max
three retries with 0.1/0.2/0.4s delays and the original key. HTTP timeout 3s.
No retries on invariant mismatch, conflict or insufficient funds.

1. Competing debits: eight distinct keys each debit 200 from a wallet seeded 1000;
   exactly five successes, three insufficient-funds results, final source zero.
2. Concurrent credits: eight funded sources each credit target 100; eight success,
   target +800, zero lost updates.
3. Mixed: eight deterministic incoming/outgoing operations sharing accounts,
   enough funding for all, expected final balances computed from committed entries.
4. Same-key: eight identical calls yield one transaction/two entries/one event and
   eight identical eventual results; changed-payload key gets 409. Repeat after restart.
5. Reversal/seed race: eight concurrent attempts, exactly one financial effect;
   a seed reversal after spending 1 of its initial 100 must fail with full rollback.

Report template (also for reconciliation): date/commit, Python/dependency and
SQLite versions, OS/CPU/RAM, DB mode/storage, worker count, workload/input seed,
request count, success/conflict/retry counts, wall completion time, p50/p95 if
measured, all configured deadlines, per-currency totals, negative wallet count,
expected/actual balances, discrepancies and PASS/FAIL. Throughput is descriptive;
correctness is the pass criterion, not a fabricated performance threshold.

## Skill evaluation procedure (TQ-7)

For each skill read evals/cases.yaml and execute the case in a temporary fixture;
expected=fail means nonzero exit or explicitly incomplete human workflow. Compare
actual result and preserve command, exit, step output, duration and evaluator.
Automated tests cover representative failure fixtures and local-check cleanup;
human testing must additionally verify note quality, citations and decisions.
Never run brain skills against real vault with write automation: scripts are
read-only. A valid preflight is not a completed human workflow. On this baseline,
brain skills must fail strict preflight until humans supply navigation and notes.
Record results in docs/testing/stage-2-results.md; humans log runs in brain/log.md.

## Commands and CI result schema (TBD-3 CLOSED)

`make check` runs Ruff, strict mypy and at least 92% branch-aware coverage.
`make build` creates the wheel, including SQL migrations.
`python -m pytest tests/integration/test_contract.py` validates
OpenAPI and full generated-schema equality. `python scripts/local_check.py` builds,
tests, starts an isolated server and fetches admin reconciliation, with build/test
timeouts 120s each, readiness 10s, fetch 3s, terminate 3s then kill/wait 3s.
No nested local-check invocation inside pytest.

CI on every push/PR uses Python 3.12 and fresh filesystem, runs quality, build,
brain/skill validators, OpenAPI test, Mermaid render and secret scan, and uploads
JUnit/coverage/local-check output. The `docker-smoke` job boots the built image
and runs all of `tests/e2e/` in a separate container from that image. Each case
gets a disposable database. Build uses an isolated
PEP 517 environment. Logs/results record `step`, `status` PASS/FAIL, `command`,
`exit_code`, `duration_seconds`, `commit` and `environment`; JUnit supplies per-test
results and the text stage report records human checks. Human evidence is visibly
pending rather than silently counted as passing. CI cannot be called green until
an actual run is observed; local equivalent results are reported separately.


The human CI evidence note uses the existing `tools/brain_schema.yaml`: required
frontmatter `title`, `type: experiment`, `created: YYYY-MM-DD`, `requirements`
(e.g. `[TQ-5, NFR-1]`) and nonempty `sources` containing the real CI run URL and
commit. Body records environment, workload, commands, configured deadlines,
PASS/FAIL, failures and links to the test report/issue/PR; link it from index/log.
A human authors and peer-reviews this note. No generated note or invented CI URL
satisfies the requirement. This closes the CI-note-schema part of TBD-3.
