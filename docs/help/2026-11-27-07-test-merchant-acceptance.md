# Merchant HTTP and restart acceptance

## 1. What changed

Added a real uvicorn HTTP acceptance test using a fresh temporary SQLite database, ephemeral credentials, local provisioning and the disposable seed CLI. Added HTTP refund authentication, malformed amount, ownership and disabled-module coverage. Production behavior is unchanged in this test-only commit.

## 2. Why

TQ-3 and TQ-5 require the financial workflow to work through HTTP on isolated storage. EXT-1 through EXT-4 need evidence that CLI, authentication, reservations, settlement, fees and refunds compose across actual server restarts. A mocked fetch client or in-memory provider would not exercise those boundaries.

## 3. How it works

The acceptance test starts a loopback server on an ephemeral port with bounded readiness and request timeouts, provisions a merchant locally and seeds a new wallet through the existing CLI. It authorizes 600 of 1000 minor units, fires competing 300-unit core transfers, captures with a 15-unit fee, refunds 85, verifies exact replay and checks 1985 units on each reconciliation side. It restarts the server twice, including with all extensions disabled, then always stops its subprocesses.

## 4. How it was verified

pytest tests/e2e/test_merchant_workflow.py tests/integration/test_payments.py -q: 16 passed. make check: 236 passed with 96.71% coverage; Ruff and strict mypy passed. make build produced the wheel. This commit adds acceptance evidence for behavior already implemented by the test-first prerequisite commits; it introduces no new runtime behavior needing a red phase.

## 5. Risks, edge cases, and what could break

Socket allocation has the usual bounded bind-to-start interval; tests fail if readiness or request deadlines are exceeded. Generated credentials stay in memory/environment and no server log is captured. The e2e database is disposable and never reuses operator or production data. Fee retention is visible in the asserted final balances.

## 6. Rollback / how to revert safely

Revert this test commit if the harness itself is defective; retain equivalent acceptance coverage before releasing. No application files or persistent migrations change, and temporary servers and databases are cleaned up by the test context managers and pytest fixtures.

## 7. Traceability row

| Requirement | Issue | PR | Test | Skill | Brain note |
| --- | --- | --- | --- | --- | --- |
| EXT-1–EXT-4, TQ-3, TQ-4, TQ-5, NFR-4, NFR-6 | #38, #39, #40, #41 | Pending human review of this task branch | pytest tests/e2e/test_merchant_workflow.py tests/integration/test_payments.py -q: 16 passed. make check: 236 passed with 96.71% coverage; Ruff and strict mypy passed. make build produced the wheel. This commit adds acceptance evidence for behavior already implemented by the test-first prerequisite commits; it introduces no new runtime behavior needing a red phase. | local-check | PENDING-HUMAN: Distill merchant http and restart acceptance decisions and record the significant AI session. |

## 8. Suggested owner and Conventional Commit message

Suggested owner B. Conventional Commit: `test(merchant): verify real HTTP and restart acceptance`. Ownership is proposed; the actual commit author remains the configured operator. A teammate must independently review this AI-assisted change and explain its behavior during the live walkthrough.
