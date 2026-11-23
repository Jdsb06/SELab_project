# Stage 2 verification results

Date: 23 November 2026, Asia/Kolkata. Local checkout, macOS arm64, Python 3.12.5,
SQLite 3.45.3, FastAPI 0.165.0, Pydantic 2.14.4, uvicorn 0.54.0, pytest 9.2.0,
OpenAPI validator 0.9.0. These are observed versions, not deployment guarantees.

| Check | Observed result |
| --- | --- |
| Ruff lint/format and strict mypy | PASS (`make check`) |
| Full test suite | PASS, 122 tests; 94.21% coverage (90% minimum; see coverage.xml) |
| OpenAPI 3.1 validation and generated FastAPI equality | PASS in tests/integration/test_contract.py |
| Empty migration, repeat, reopen, checksum and failed-batch rollback | PASS; migration provider has 100% measured branch coverage |
| Direct SQL immutable UPDATE/DELETE/REPLACE, amounts, balances, FKs and uniqueness | PASS |
| Wheel packaging | PASS; SQL included, wheel extracted outside checkout and initialized fresh DB |
| Real local-check | PASS build, tests, server and authenticated empty reconciliation; process cleaned up |
| Mermaid diagrams | PASS, six SVGs rendered (component, sequence, two state machines, deployment, ER) |
| Markdown and local links | PASS through tools.check_docs; HTML in dist/docs |
| Gitleaks 8.30.0 local source snapshot | PASS, no leaks found; source selected with Git ignore rules |
| Agent Skills quick validator | PASS for all four skills |
| Repository skill/brain bootstrap validators | PASS with expected PENDING-HUMAN warnings |
| Hosted GitHub Actions | NOT RUN from this session; workflow is configured, no remote green run claimed |

## TQ-7 skill evaluation

The skills follow the [Agent Skills format](https://agentskills.io/specification).
Each has scripts/ and evals/cases.yaml. Automated cases execute against temporary
fixtures; they do not write to the real brain/ vault.

| Skill | Automated evidence | Human outcome |
| --- | --- | --- |
| local-check v1 | Real successful run; mocked build/test failures, early server exit, readiness timeout, bad reconciliation, terminate-to-kill cleanup all match expected pass/fail | Human can rerun as review evidence |
| brain-ingest | Valid sourced fixture preflight passes without mutation; missing navigation/source and broken evidence fail | PENDING-HUMAN source review, notes, links and run log |
| brain-refine | Valid vault and duplicate-candidate inspection pass; invalid navigation/links fail without mutation | PENDING-HUMAN real PARA organization, merge/link review and run log |
| brain-query | Matching fixture returns source locations; empty/no-match query and invalid vault fail | PENDING-HUMAN real question, cited synthesis, uncertainty and run log |

`tests/unit/test_brain_workflow.py` verifies fixture vault bytes stay unchanged.
No real brain notes, index or log were created by this task. The real vault still
lacks its human navigation and evidence, so strict validation is expected to fail;
this is not a completed human skill run or Stage 2 submission approval.

## Findings corrected during verification

Migration initialization initially closed its connection before context exit;
regression checks now cover reopen and cleanup. Wheel configuration initially
included SQL twice; Hatchling's normal package inclusion is verified instead.
A sequence-note semicolon failed Mermaid parsing and was corrected. SQL review
found INSERT OR REPLACE could bypass delete triggers under default recursive
trigger behavior; identity/unique-key insert guards and regressions now reject it.

The test client emits one upstream httpx deprecation warning. It does not fail
this supported baseline. Day 3 FR/concurrency/fault-injection suites listed in
test-plan.md remain implementation work; passing schema tests does not prove
financial correctness. CI artifacts include JUnit, coverage, diagrams and local
smoke output when a hosted run occurs.


## Commit handoff status - 23 November 2026

The Day 2 working tree is being committed to the explicitly requested
`design_features` branch. Local verification was rerun on the same source in a
disposable copy: 122 tests passed with 94.21% coverage, local-check passed all
four steps, and six Mermaid diagrams rendered. Both strict validators failed
(exit 1): real vault index/log, research notes and skill citations remain absent.
Human brain runs, stage review and AI-session evidence are not complete.

The GitHub audit also found the newer [SRS v1.2 amendment](https://github.com/Jdsb06/SELab_project/blob/main/docs/srs/SRS-1.2-amendment.md)
and existing requirement issues, including canonical EXT-1..8 in issues #38..45.
Reconcile the local v1.1-based extension numbering and design before approval:
authorization holds/expiry, local merchant key provisioning with metadata-only
API responses, atomic capture fees, payout state inspection, merchant statements
and rate limits need follow-up. Existing issues were unassigned at inspection;
agree owners and reuse issue links rather than duplicating them.

There is no hosted Day 2 CI result or human PR review to report. A successful
main-branch run belongs to a different commit and is not evidence for this work.
The root SRS PDF is a supplied input and remains untracked; the remote baseline
already carries the SRS under docs/srs/. No brain evidence was fabricated.
