# Stage 4 core walkthrough results

3 December 2026 · Stage 4 issue [#59](https://github.com/Jdsb06/SELab_project/issues/59)

Codex ran this rehearsal on [`0ebf0a94a6896ab497b2793df95a065a3364e919`](https://github.com/Jdsb06/SELab_project/commit/0ebf0a94a6896ab497b2793df95a065a3364e919), the `main` head observed for this run. The environment was macOS 27.2.1 arm64, Python 3.12.5, SQLite 3.45.3 and Node 24.4.1. The HTTP client connected to Uvicorn on loopback with a temporary SQLite WAL database, `LEDGER_EXTENSIONS=""`, `EXT_DASHBOARD=false`, and a generated administrator credential.

The project brief §§2–4 defines the core workflows and rollback testing. The AI-Assisted SDLC workflow §7 and the [frozen SRS v1.1](../srs/Financial_Ledger_SRS_2.pdf) §6.5 require a live client demonstration, live skills and a note-to-test walkthrough. The [README core workflow](../../README.md#run-the-full-core-workflow) documents how to run the HTTP and CLI steps.

## Observed HTTP and CLI results

Balances are sender / recipient in integer paise. Each row passed in the same disposable ledger.

| Requirement | Action | Observed result |
| --- | --- | --- |
| Extension-off baseline | Check health, dashboard, and merchant intent endpoint | Health returned `{"status":"ok"}`. `GET /app` and `POST /v1/payment-intents` returned 404. |
| FR-1 | Create and read two INR wallets, then invoke `python -m app.cli seed --wallet … --amount 1000` | Wallet creation returned 201 and reads showed 0 / 0. The seed posted a 1000-paise debit and credit, yielding 1000 / 0. Repeat seeding exited 1 with the unused-wallet error. |
| FR-2 | Transfer 200, replay the same request, then reuse the key with 201 paise | The transfer and exact retry returned HTTP 201 with byte-identical bodies. The changed payload returned 409 `idempotency_conflict`. Balances were 800 / 200. |
| FR-3 | Submit two 600-paise debits against the same sender using distinct keys and a two-client-thread barrier | One returned 201 and one returned 409 `insufficient_funds`. Balances were 200 / 800. Both responses completed in 0.004 s in this run with an 8 s HTTP timeout, 5 s barrier timeout and 10 s future timeout. |
| FR-4 | Read the original 200-paise transfer, reverse it, replay that reversal, and try a second reversal key | The reversal returned 201 with the original ID and two equal-amount entries in opposite directions. Lookup returned the original entries and the derived `reversed_by` link. Exact reversal replay returned the same response, and the second key returned 409 `already_reversed`. Balances were 400 / 600. |
| FR-5 | Read reconciliation with and without the admin credential | The request without the credential returned 401. The authenticated response returned 200, status `ok`, four transactions, 2000 paise each in debits and credits, matching wallet comparisons, and no discrepancies. |

## Skills and regression checks

| Command | Observed result |
| --- | --- |
| `.venv/bin/python skills/simulate-transfer/scripts/run.py` | Exited 0. The separate skill ledger reached 550 / 450 after two affordable concurrent transfers and reconciled four transactions at 1450 paise on each side. |
| `.venv/bin/python skills/local-check/scripts/run.py` | Exited 0. Wheel build, 253 tests, loopback readiness and the authenticated empty-ledger reconciliation fetch passed. |
| `.venv/bin/python skills/brain-query/scripts/run.py --query 'BEGIN IMMEDIATE'` | Exited 0 and located the SQLite concurrency note. The human-reviewed explanation and vault run log are pending. |
| `.venv/bin/python skills/brain-ingest/scripts/run.py --source <title>` | The rollback test and reversal ADRs both passed preflight. The assigned author reviews the sources and writes the notes. |
| `LEDGER_EXTENSIONS='' EXT_DASHBOARD=false make check` | Exited 0. Backend lint, typing, and 253 tests passed with 94.10% coverage against the 92% gate. Frontend lint, typing, 16 tests, build, and generated type drift check passed. |
| `.venv/bin/python -m pytest -q tests/integration/test_atomic_transfer.py tests/integration/test_reversals.py tests/integration/test_concurrency.py tests/integration/test_reconciliation.py tests/e2e/test_wallet_workflows.py` | 30 passed, including injected rollback, reversal replay and races, reconciliation discrepancy reporting, and the complete core workflow. |
| `.venv/bin/python -m tools.validate_skills --strict` and `.venv/bin/python -m tools.validate_brain --strict` | Both exited 0 on the tested vault. |
| `actionlint` and `.venv/bin/python -m tools.check_docs` | Both exited 0 on the tested baseline. |

Pytest emitted one upstream Starlette TestClient deprecation warning. The HTTP walkthrough and all listed quality checks passed.

## Rollback and reversal regression evidence

- In `test_db_failure_after_entries_rolls_back_and_key_is_retryable`, a trigger aborts the account balance update after the transaction and entries have been inserted. `assert counts(database) == before` compares transactions, entries, idempotency keys and events. The next two assertions verify balances of 100 and 0. After the trigger is removed, the same key succeeds with HTTP 201. The provider rolls back the whole write transaction when the statement aborts. [Fault-injection test](../../tests/integration/test_atomic_transfer.py#L35) · [SQLite write context](../../app/providers/sqlite/__init__.py#L82)
- The reversal regression checks both original entries, their opposite-direction counterparts, and the original and reversal links. The service checks for an existing reversal while holding the writer lock and the schema enforces a unique `reversal_of`. Exact replay returns the stored response, while a new key for the same original returns `409 already_reversed`. The concurrent reversal regression verifies one reversal transaction and one event. [ADR 0005](../adr/0005-immutability.md) · [ADR 0006](../adr/0006-reversals.md) · [Reversal regressions](../../tests/integration/test_reversals.py#L36)

## Traceability example for the live walkthrough

1. Start with the [SQLite concurrency note](https://github.com/Jdsb06/SELab_project/blob/0ebf0a94a6896ab497b2793df95a065a3364e919/brain/resources/sqlite-concurrency.md#why-our-team-chose-begin-immediate) and [FR-3 issue #3](https://github.com/Jdsb06/SELab_project/issues/3).
2. Show [ADR 0002](https://github.com/Jdsb06/SELab_project/blob/0ebf0a94a6896ab497b2793df95a065a3364e919/docs/adr/0002-sqlite-wal.md#decision-outcome). It puts the balance check and all posting writes in one SQLite write transaction.
3. Follow [`LedgerService.transfer`](https://github.com/Jdsb06/SELab_project/blob/0ebf0a94a6896ab497b2793df95a065a3364e919/app/application/ledger.py#L141) to [the provider's `BEGIN IMMEDIATE` context](https://github.com/Jdsb06/SELab_project/blob/0ebf0a94a6896ab497b2793df95a065a3364e919/app/providers/sqlite/__init__.py#L82). The second transfer checks available funds after the first commit.
4. Show [the competing-transfer regression](https://github.com/Jdsb06/SELab_project/blob/0ebf0a94a6896ab497b2793df95a065a3364e919/tests/e2e/test_wallet_workflows.py#L107). Its independent keys yield one complete posting and exact balances after the rejected debit. The core implementation and later acceptance coverage landed through [#64](https://github.com/Jdsb06/SELab_project/pull/64) and [#87](https://github.com/Jdsb06/SELab_project/pull/87).

## Hosted checks and acceptance

The [main CI run](https://github.com/Jdsb06/SELab_project/actions/runs/46662142853) and [frontend run](https://github.com/Jdsb06/SELab_project/actions/runs/46662142062) succeeded for the tested SHA. The [Docker job](https://github.com/Jdsb06/SELab_project/actions/runs/46662142853/job/142694305436) built and smoke-tested the image, ran its end-to-end suite, and published scan and SBOM evidence. The [conditional CodeQL run](https://github.com/Jdsb06/SELab_project/actions/runs/46662142226) was skipped.

- PENDING-HUMAN: Kanav Kumar leads the Stage 4 session, reruns the live checks and records attendees, revision, actual outcomes and changes requested in `brain/projects/stage-4-review.md` and the vault log.
- PENDING-HUMAN: Kanav writes and indexes sourced notes on rollback fault injection and immutable reversals, and records the AI-assisted rehearsal in an AI-session note. The two research citations support NFR-2/TQ-2 and FR-4 respectively.
- Dayal Gupta's review is recorded for the follow-up report: [approval of #102](https://github.com/Jdsb06/SELab_project/pull/102#pullrequestreview-6192900524) on `ed3ffa73fe25d15e017afea2c09bf7f3784f78a9`. This approves the AI-assisted report; the human-led live session and Stage 4 review note above remain pending. Ayush Patel records the final checked revision and release tag after team sign-off.

## Verification rerun on 4 December 2026

AI-assisted verification used [`105cec465606f8142507d1efbf78a809b756c742`](https://github.com/Jdsb06/SELab_project/commit/105cec465606f8142507d1efbf78a809b756c742), the observed `main` head after the rehearsal report merged. The environment was macOS 27.2.1 arm64 with Python 3.12.5 and SQLite 3.45.3. The rerun used a fresh loopback SQLite ledger with extensions and the dashboard disabled.

| Check | Observed result |
| --- | --- |
| FR-1 and FR-2 | Wallet reads showed 0 / 0. CLI seeding gave 1000 / 0 and repeat funding exited 1. Transfer of 200 paise resulted in 800 / 200. Exact replay returned the same HTTP 201 body. A changed amount with the same key returned 409 `idempotency_conflict`. |
| FR-3 | Two 600-paise debits competed for the 800-paise wallet balance. One committed and the other returned 409 `insufficient_funds`. Both responses completed in 0.004 s with the configured 8 s HTTP, 5 s barrier, and 10 s future timeouts. Balances were 200 / 800. |
| FR-4 and FR-5 | The reversal inverted the first transfer's postings and preserved its original entries. Exact reversal replay returned the same response and a second key returned 409 `already_reversed`. Final wallet balances were 400 / 600. The authenticated report counted four transactions, 2000 paise on each side, matching balances, and no discrepancies. Without the admin credential the endpoint returned 401. |
| `simulate-transfer` | Exited 0. A separate ledger ended at 550 / 450 and reconciled four transactions at 1450 paise per side. |
| `local-check` | Exited 0. The wheel built, 388 tests passed, the server started, and the authenticated empty-ledger reconciliation fetch passed. |
| `brain-query` and `brain-ingest` | Querying `BEGIN IMMEDIATE` found the SQLite concurrency note. The rollback and reversal ingest preflights exited 0. Both strict validators passed. |
| `LEDGER_EXTENSIONS='' EXT_DASHBOARD=false make check` | Exited 0. 388 backend tests passed at 95.72% combined coverage and 92.35% branch coverage. All 17 frontend tests, build, and contract type drift checks passed. |

Pytest reported one Starlette TestClient deprecation warning. Hosted backend, Docker and frontend runs passed on the tested revision. [Backend CI](https://github.com/Jdsb06/SELab_project/actions/runs/47372959325) · [Docker smoke and image tests](https://github.com/Jdsb06/SELab_project/actions/runs/47372959325/job/145180635145) · [Frontend CI](https://github.com/Jdsb06/SELab_project/actions/runs/47372959227)

The live session, review note and author-logged skill runs are pending under [#59](https://github.com/Jdsb06/SELab_project/issues/59). [#33](https://github.com/Jdsb06/SELab_project/issues/33) still needs the human Stage 1 review. The repository and the [open Stage 1 research draft](https://github.com/Jdsb06/SELab_project/pull/101) had no reviewed Stage 1 note to link.

## Evidence-link check — 4 December 2026

Codex checked the current records for Dayal's evidence draft. [#59's follow-up comment](https://github.com/Jdsb06/SELab_project/issues/59#issuecomment-7417648199) links the tested application SHA `105cec465606f8142507d1efbf78a809b756c742`, #102 and its CI evidence. Dayal's approval above covers the report head `ed3ffa73fe25d15e017afea2c09bf7f3784f78a9`; #102 merged as `d165c7f845e71131c7cdf2993407fc103c571e88`. No human-led live results or `brain/projects/stage-4-review.md` were present. Keep #59 open for those items.

Correction to the historical status above: #101 is now merged and its three resources are reviewed; it still does not supply the missing Stage 1 review note. [Dayal's ingest status](stage-1-skill-evaluation.md#4-december-2026--dayal-ingest-evidence-draft) and [citation gap handoff](../reports/dayal-evidence-2026-12-04.md#human-tasks-and-unresolved-citations) track the remaining work without claiming stage completion.

## Submission follow-up — 5 December 2026

[PR #108](https://github.com/Jdsb06/SELab_project/pull/108) added Kanav's
[written rehearsal review](../../brain/projects/stage-4-review.md) and
research notes on [rollback](../../brain/resources/atomic-rollback-tests.md)
and [reversals](../../brain/resources/immutable-reversal-behavior.md).
[Dayal's approval](https://github.com/Jdsb06/SELab_project/pull/108#pullrequestreview-6194222209)
covers that PR. The live walkthrough remains open in
[#59](https://github.com/Jdsb06/SELab_project/issues/59).

| Owner | Remaining evidence |
| --- | --- |
| Kanav | Run the [core demo](../../README.md#run-the-full-core-workflow) with extensions off. Show exact transfer replay, competing debits, reversal and reconciliation. Run `simulate-transfer`, `local-check` and `brain-query` live. Add the date, attendees, tested SHA and actual results to the stage review and vault log. Review the rollback and reversal sources. |
| Dayal | Review Kanav's live record, confirm the reconciliation and PARA notes, and record the manual [dashboard acceptance](dashboard-manual-acceptance.md). Link the accepted evidence in #59 and #104. |
| Ayush | Complete the Stage 1 review with the team, verify the final merged SHA and record the team's decisions on that image's scan findings. After sign-off, publish the release and link the workflow, assets and image digest in #59. |

The 5 December command-line rehearsal ran with extensions and the dashboard
disabled on `f0806f8`. `simulate-transfer` passed and finished with balances
of 550 and 450 paise. Reconciliation reported four transactions and 1,450
paise on each side. `local-check` built the wheel, passed 391 tests, started
the server and read an empty-ledger reconciliation. `brain-query` found
[the SQLite concurrency note](../../brain/resources/sqlite-concurrency.md).
These are automated rehearsal results.

The [Brain index](../../brain/index.md) lists ten research files. Kanav and
Dayal each have two files awaiting source review. Record each review and
ingest run under the person who performed it, then link the Stage 1 review
and accepted notes in the [ingest evidence](stage-1-skill-evaluation.md).

Run the live walkthrough against disposable data. The [rehearsal](#verification-rerun-on-4-december-2026)
gives the expected behavior and the [concurrency trail](#traceability-example-for-the-live-walkthrough)
provides the note-to-ADR-to-code-to-test example. Keep each run attributed
to the person who performed it, and list any remaining question in the
review record.
