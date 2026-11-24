# Verify skill citations

```text
docs/reports/day-2-r10.md         | 1 +
 docs/testing/stage-2-results.md   | 4 ++++
 tests/unit/test_brain_workflow.py | 8 ++++++--
 3 files changed, 11 insertions(+), 2 deletions(-)
```

## 1. What changed

Updated `test_repository_standard_skills` to require the four Stage 2 skill definitions to exist and their citations to resolve. Recorded the first hosted check in the Stage 2 results and R10.

## 2. Why

The initial hosted run still expected exactly four pending citations after PR #60 added real links. That assertion rejected the completed vault even though strict validation passed.

## 3. How it works

The test checks the required skill filenames, then uses the existing validator and asserts that both diagnostics lists are empty. The separate fixture tests still cover missing citations and broken links.

## 4. How it was verified

Reproduced the old assertion locally, then reran `make check` in the Ubuntu snapshot with Python 3.12.13. All 122 tests passed with 94.21% coverage. Both strict validators and documentation link checks passed.

## 5. Risks, edge cases, and what could break

A missing required Stage 2 skill or an unresolved citation will fail the test. Additional skills are allowed and validated by the same validator. The test does not replace human review of the cited evidence.

## 6. Rollback / how to revert safely

If the evidence commit and this test adjustment must be removed, revert both as a reviewed change so the expectations match the skill files. No database or deployment changes are involved.

## 7. Traceability row

| Requirement | Issue | PR and results | Test | Skills and notes |
| --- | --- | --- | --- | --- |
| TQ-7, SB-3 | [#23](https://github.com/Jdsb06/SELab_project/issues/23), [#34](https://github.com/Jdsb06/SELab_project/issues/34) | [PR #60](https://github.com/Jdsb06/SELab_project/pull/60), [hosted verification record](../testing/stage-2-results.md#hosted-evidence-pr-check--24-november-2026) | `tests/unit/test_brain_workflow.py` and `tools.validate_skills --strict` | brain-ingest, brain-refine, brain-query, local-check. [Run log](../../brain/log.md) |

## 8. Suggested owner and Conventional Commit message

Owner B (`Jdsb06`), reviewer C (`Ayush-patel9`). Commit subject `test(brain): verify completed skill citations`.
