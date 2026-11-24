# Correct day lead rotation

```text
brain/projects/stage-2-review.md |  2 +-
 docs/design/dev-plan.md          | 12 ++++++------
 2 files changed, 7 insertions(+), 7 deletions(-)
```

## 1. What changed

Recorded Ayush as Day 1 lead, Dayal as Day 2 lead, Jashandeep as Day 3 lead, and Kanav as Day 4 lead. Updated the Stage 2 review to match.

## 2. Why

The milestone table should show who coordinated each day so the team knows who owns the next implementation handoff.

## 3. How it works

Read the milestone table for day leads and the work-package tables for the assignees of individual GitHub issues.

## 4. How it was verified

Checked the four leads against the team’s rotation, then ran strict brain and skill validation, the staged help check, and the documentation link checker.

## 5. Risks, edge cases, and what could break

A milestone lead may coordinate issues with different assignees. The plan records both roles so reviewers can trace responsibility.

## 6. Rollback / how to revert safely

A reviewed documentation revert can restore the prior milestone table and review wording. Regenerate the help index and attach the revert’s help file.

## 7. Traceability row

| Requirement | Issue | PR | Verification | Evidence |
| --- | --- | --- | --- | --- |
| SE-4, SB-2 | [#28](https://github.com/Jdsb06/SELab_project/issues/28), [#33](https://github.com/Jdsb06/SELab_project/issues/33) | [#60](https://github.com/Jdsb06/SELab_project/pull/60) | Strict vault and skill checks, documentation rendering | [Development plan](../design/dev-plan.md), [Stage 2 review](../../brain/projects/stage-2-review.md) |

## 8. Suggested owner and Conventional Commit message

Jashandeep (`Jdsb06`) records the rotation. Suggested reviewer Ayush (`Ayush-patel9`). Commit subject `docs(plan): correct the daily lead rotation`.
