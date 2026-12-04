# Restore sorted help index

```text
docs/help/README.md | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
```

## 1. What changed

Regenerated the commit help index after merging main into PR #101.

## 2. Why

The conflict resolution appended the Stage 4 follow-up entry out of order. CI requires the index to match the sorted generator output.

## 3. How it works

The generator lists every numbered Markdown help file in filename order and writes links to the index.

## 4. How it was verified

The generator check reproduced the stale index before the fix. The regenerated index, staged help file check, and staged whitespace check passed.

## 5. Risks, edge cases, and what could break

Future merges that add help files on both sides can produce a stale index. Regenerate the index when resolving the conflict.

## 6. Rollback / how to revert safely

Revert this documentation commit to restore the previous index. Regenerate the index before submitting any rollback for review.

## 7. Traceability row

[PR #101](https://github.com/Jdsb06/SELab_project/pull/101) → [SE-5 traceability](https://github.com/Jdsb06/SELab_project/issues/29) → `tools.new_help --check-index`.

## 8. Suggested owner and Conventional Commit message

Owner A (Ayush Patel). Commit: `docs(help): restore sorted help index after merge`.
