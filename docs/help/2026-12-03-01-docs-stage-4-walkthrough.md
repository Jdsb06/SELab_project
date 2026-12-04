# Stage 4 walkthrough

```text
docs/testing/stage-4-results.md | 48 +++++++++++++++++++++++++++++++++++++++++
 1 file changed, 48 insertions(+)
```

## 1. What changed

Added the Stage 4 results report and refreshed the commit help index. The report records the exact main revision, the HTTP and CLI outcomes, the three walkthrough skill runs, the traceability example and hosted CI links.

## 2. Why

Issue #59, SRS v1.1 §6.5 and the course SDLC Stage 4 workflow require demonstrated FR-1 through FR-5 behavior, evaluated skills and a path from a vault note to a test. The report records observed rehearsal results and the remaining acceptance steps.

## 3. How it works

Use the core workflow in the README with a disposable database, the merchant flags empty and the dashboard disabled. Follow the results from wallet creation to reconciliation, then use the SQLite concurrency note to navigate to ADR 0002, the provider transaction and the competing-debit regression.

## 4. How it was verified

On `0ebf0a94a6896ab497b2793df95a065a3364e919`, the extension-off HTTP rehearsal passed FR-1 through FR-5. `make check` passed 253 Python tests at 94.10% coverage and 16 frontend tests. Thirty focused tests passed. `simulate-transfer` and `local-check` passed and `brain-query` found the cited note. Check the candidate with `tools.check_docs`, both strict validators, `tools.new_help --check-index` and `tools.check_help --staged`. [Base CI](https://github.com/Jdsb06/SELab_project/actions/runs/46662142853) · [Base frontend CI](https://github.com/Jdsb06/SELab_project/actions/runs/46662142062)

## 5. Risks, edge cases, and what could break

The results are tied to one SHA. Retest the exact reviewed revision if the code changes before the live session or release. The two competing requests share an 800-paise balance and must produce one commit and one insufficient-funds response. A successful preflight still requires the human-reviewed query and log. Vault authorship, independent review and release approval remain pending.

## 6. Rollback / how to revert safely

If the report is superseded, amend it through another reviewed documentation commit with its own help record. Reverting this report and refreshing the help index requires only documentation changes.

## 7. Traceability row

| Requirement | Issue | PR | Test | Skill | Brain note |
| --- | --- | --- | --- | --- | --- |
| FR-1 through FR-5, SK-1, SK-2, SK-5, TQ-7, SE-5, SB-2 | [#59](https://github.com/Jdsb06/SELab_project/issues/59), [#33](https://github.com/Jdsb06/SELab_project/issues/33) | [Stage 4 evidence PR](https://github.com/Jdsb06/SELab_project/pulls?q=is%3Apr+head%3Adocs%2Fkanav-stage-4), [core closeout #64](https://github.com/Jdsb06/SELab_project/pull/64), [acceptance integration #87](https://github.com/Jdsb06/SELab_project/pull/87) | [Core workflow](../../tests/e2e/test_wallet_workflows.py), [Stage 4 results](../testing/stage-4-results.md) | [simulate-transfer](../../skills/simulate-transfer/SKILL.md), [local-check](../../skills/local-check/SKILL.md), [brain-query](../../skills/brain-query/SKILL.md) | [SQLite concurrency](../../brain/resources/sqlite-concurrency.md). PENDING-HUMAN: Kanav authors the Stage 4 review, rollback and reversal notes and logs the live skill runs. |

## 8. Suggested owner and Conventional Commit message

Owner C, Kanav Kumar (@KINGKK-007), leads the walkthrough. Dayal Gupta (@DayalGupta03) is the suggested independent reviewer. Commit subject `docs(testing): record stage 4 walkthrough evidence`.
