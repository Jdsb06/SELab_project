# Release tag checklist

```text
CONTRIBUTING.md | 34 ++++++++++++++++++++++++++++++----
 1 file changed, 30 insertions(+), 4 deletions(-)
```

## 1. What changed

`CONTRIBUTING.md` now uses the v1.0.0 release candidate, gives the clean-main and tag checks, and identifies the hosted artifacts the release owner should verify.

## 2. Why

SE-4 and SE-7 include release handoff. The old v0.1.0 example now fails the script's version check. A fixed legacy example gives operators no guidance on selecting the version from current project metadata or confirming an existing remote tag.

## 3. How it works

The operator runs the version-matched dry run and checks the emitted plan. Before tagging, compare local and remote main against the reviewed commit and inspect existing tags. The tag-triggered workflow verifies ancestry, builds, smoke-tests and publishes the artifacts.

## 4. How it was verified

`bash scripts/release.sh --dry-run v1.0.0` exited 0 and printed the wheel, image and changelog plan. `test ! -e dist/v1.0.0` confirmed the dry run wrote no release directory. The documented publication steps were checked against the workflow.

## 5. Risks, edge cases, and what could break

Writing a version tag starts release automation. The operator verifies the exact commit and release gates before creating it; an existing tag requires investigation. The dry run alone only checks the plan and version.

## 6. Rollback / how to revert safely

Revert this commit to remove the revised release checklist. Release workflows and tags are unaffected by a documentation revert.

## 7. Traceability row

| Requirement | Issue | PR | Test | Skill | Brain note |
| --- | --- | --- | --- | --- | --- |
| SE-4, SE-7 | [#59](https://github.com/Jdsb06/SELab_project/issues/59) | PENDING-HUMAN: Link the operator guide review. | `bash scripts/release.sh --dry-run v1.0.0` | [local-check](../../skills/local-check/SKILL.md) | [[resources/protected-branches-release-evidence]] |

## 8. Suggested owner and Conventional Commit message

Suggested owner C for the Stage 4 release checklist with B reviewing CI. Commit `docs(release): update the v1.0.0 tag checklist`.
