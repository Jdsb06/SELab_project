# Merchant guide and prerequisite handoff

## 1. What changed

Added the local merchant user guide and the complete prerequisite R10 report, exact branch/push commands and PR bodies. Updated README, data model, traceability and previous help trace rows with actual PR and test links. The report records all seven proposed owners and remaining human evidence obligations.

## 2. Why

SE-5 and SE-7 require teammates to reproduce the API and explain financial behavior. R10 requires truthful scope, verification, CI expectations, ownership and human tasks. The report distinguishes implemented EXT-1 through EXT-4 from the still-pending dashboard, payouts, delivery, statements and rate limiting so later work starts from the real baseline.

## 3. How it works

The guide provisions metadata locally, seeds only a fresh disposable wallet through the original terminal CLI, and runs authorization, contention, fee capture, replay and refund with keys kept in the environment. Traceability connects requirements to existing issues, the seven review branches and executable tests. The R10 report records successful local and hosted evidence plus the independent-review merge gate and source-reading waiver.

## 4. How it was verified

Implementation make check passed 236 tests with 96.71% coverage; make build, both core skill runners, strict validators, Gitleaks and pip-audit passed. The first documentation draft failed hosted Ruff because the Python guide block was not formatted. Ruff formatted that block before the draft commit was replaced; the retained make lint gate prevents recurrence. The final full make check is required alongside pytest tests/unit/test_docs.py tests/unit/test_help_files.py -q, tools.check_docs, tools.new_help --check-index, tools.check_help --staged and git diff --cached --check; expect exit 0. Hosted CI must pass on the final head.

## 5. Risks, edge cases, and what could break

The manual guide requires one configured terminal and a new disposable database for each complete run. Existing holds stay active until expiry while payment routes are off, and platform fees are retained on refund. Local Docker was unavailable; use hosted image-smoke evidence. No approval or passing dashboard acceptance is inferred from the prerequisite work.

## 6. Rollback / how to revert safely

Revert this documentation commit and regenerate the help index if necessary; runtime and database behavior are unchanged. Preserve PR links and human evidence that have already been reviewed. Use the preceding acceptance branch to reproduce the verified implementation without the guide changes.

## 7. Traceability row

| Requirement | Issue | PR | Test | Skill | Brain note |
| --- | --- | --- | --- | --- | --- |
| EXT-1 through EXT-4, SE-5, SE-7, R10 | [#38](https://github.com/Jdsb06/SELab_project/issues/38), [#39](https://github.com/Jdsb06/SELab_project/issues/39), [#40](https://github.com/Jdsb06/SELab_project/issues/40), [#41](https://github.com/Jdsb06/SELab_project/issues/41) | [Handoff PR](https://github.com/Jdsb06/SELab_project/pulls?q=is%3Apr+head%3Adocs%2Fmerchant-handoff) | [HTTP acceptance](../../tests/e2e/test_merchant_workflow.py), [docs validation](../../tests/unit/test_docs.py) | [local-check](../../skills/local-check/SKILL.md) | PENDING-HUMAN: Distill guide and prerequisite handoff decisions and record the significant AI session. |

## 8. Suggested owner and Conventional Commit message

Suggested owner C. Conventional Commit: `docs(merchant): publish guide and prerequisite handoff`. Ownership is proposed; the actual commit author remains the configured operator. A teammate must independently review this AI-assisted change and explain its behavior during the live walkthrough.
