# Day 7 test report

30 November 2026 · Financial Ledger · v1.0.0 candidate

## Executed checks

| Area | Observed result |
| --- | --- |
| Requirements | 33 audited FR/NFR/SK/TQ/EXT requirements linked to executable tests. The baseline had 16 gaps. [Gap report](day-7-traceability-gaps.md) |
| Backend | 387 pytest cases. Overall branch coverage 92.37%, domain branch coverage 100%, combined statement and branch coverage 95.74%. |
| Retry and reversal | 36 matrix cases. Merchant capture and refund postings are outside the public reversal contract. |
| Stateful | 1,000 generated sequences, up to 24 rules each, at seed 703. The workflows use 100 examples for PRs. |
| Crash and storage | 37 cases for SIGKILL, webhook lease recovery, bounded SQLite busy storms, and synthetic full/read-only exceptions at each core transfer write. Four additional app-session, backup and migration cases passed. |
| Stress | 20 file-backed mixed workloads × 1,152 calls. Zero timeouts. Median run throughput was 1,162 calls per second and median run p95 was 11.681 ms. Each run passed balance, effect count, reconciliation and SQLite integrity checks. [Stress results](results/stress-2026-11-30.md) |
| Soak | 20 complete randomized xdist runs after the fixture fix. All 7,740 test executions passed, including seed 7009. [Soak results](results/soak-2026-11-30.md) |
| Security | 36 targeted tests passed for the documented defensive controls. Gitleaks found zero findings across 79 reachable candidate and baseline branch commits. [Checklist](day-7-api-security.md) |
| API fuzz / ZAP | No tool results. [Fuzz evidence](results/api-fuzz-2026-11-30.md) |
| Money | Exact signed int64 boundaries, nine raw JSON inputs, 120,000 fee cases and frontend BigInt boundaries. |
| Dashboard | 17 frontend unit tests, plus 12 real-backend Playwright tests across Chromium, Firefox and WebKit. The same 12 passed against an externally started local server. |
| Mutation | 106 of 107 mutants killed, 99.07%. One equivalent survivor remained in the denominator. [Mutation results](results/mutation-2026-11-30.md) |
| Release | Clean-clone rehearsal passed on `bc76839`, including setup, make check, both simulations, dashboard local-check and the v1.0.0 release dry run. |

## Endpoint p95 baseline

The local ASGI test used 35 measured requests per endpoint after five warmup
requests. Transfer calls committed unique 1-minor-unit transfers into a
disposable SQLite ledger. Timing includes local application and storage work.

| Endpoint | Observed p95 | Budget |
| --- | ---: | ---: |
| GET /health | 4.569 ms | 60 ms |
| GET /v1/wallets/{wallet_id} | 3.813 ms | 100 ms |
| POST /v1/transfers | 5.816 ms | 125 ms |
| GET /v1/admin/reconciliation | 5.024 ms | 150 ms |

## Skills and TQ-7

| Skill | Observed result |
| --- | --- |
| simulate-transfer | Core replay and concurrent flow passed. Final wallet balances were 550 and 450 INR minor units with matching debits and credits of 1,450. The `--stripe-flow` simulation passed with matching debits and credits of 1,825. |
| local-check | Wheel build, tests, local server startup, empty-ledger reconciliation and the dashboard bundle and CSP checks passed. |
| brain-ingest | Disposable fixture preflight passed. Live run and note authorship are human-owned. |
| brain-refine | Disposable fixture preflight passed. Live run is human-owned. |
| brain-query | Disposable fixture preflight passed. Live run is human-owned. |

## Defects and verification limits

D7-01 fixed missing runtime SQLite schema restrictions. D7-02 fixed startup
dependency in two order-sensitive health tests. [Defect log](defect-log.md)

A separate loopback Uvicorn rehearsal killed the serving process immediately before commit during transfer, reversal and capture. Each recovered database retained its exact pre-crash state, passed its foreign-key check and replayed the first committed retry exactly.

Ruff, mypy, actionlint, documentation link validation, six Mermaid renders and the non-strict repo validators passed. The Python and frontend dependency audits returned zero known vulnerabilities at execution. Docker Compose configuration validation passed. The Docker daemon was
unavailable, so the image build, container demo, image scan and container ZAP
run remain unverified. Schemathesis and brute-force testing have no results.
Webhook signing, lease recovery and replay passed. The review candidate also
passed recipient signature and freshness checks in the disposable receiver.
Hosted CI, live Brain skill logs and release approval are pending.

## Reproduction

```bash
make check
.venv/bin/python -m tools.check_traceability
LEDGER_STATEFUL_EXAMPLES=1000 .venv/bin/python -m pytest -m stateful --hypothesis-seed=703
.venv/bin/python -m scripts.run_stress --workers 6 --rounds 24 --repeat 20 --date 2026-11-30
bash scripts/soak-tests.sh
.venv/bin/python -m pytest -s -m performance
npm --prefix frontend run e2e
bash scripts/rehearse-release.sh
```

The soak requires pytest-randomly and pytest-xdist. The browser run requires
Playwright browser binaries. The Compose demonstration uses
`bash scripts/demo-headless.sh` on a Docker runner.


## Review candidate follow-up

The review branch includes current GitHub main at `68b0dcf`. On this branch,
`make check` passed with 387 backend tests and 17 frontend tests. Overall
branch coverage reached 92.52%, domain branch coverage reached 100%, and
combined coverage reached 95.77%. Both strict validators passed. The three
Brain launchers completed read-only preflight with the existing SQLite source
and `BEGIN IMMEDIATE` query. A human still performs the source review, writes
any vault changes, and records the actual run and review.

The [webhook integration test](../../tests/integration/test_webhook_closeout.py)
exercised the emitted signature against the documented receiver checks.
The unmodified delivery passed at both 300-second boundaries. Changed payload
bytes, a changed signed timestamp and both 301-second offsets were rejected.
This evidence covers the local receiver fixture.
