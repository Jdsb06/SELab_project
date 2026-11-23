# Help file system

```text
.pre-commit-config.yaml       |  5 +--
 Makefile                      |  3 +-
 tests/unit/test_help_files.py | 94 +++++++++++++++++++++++++++++++++++++++++++
 tools/check_help.py           | 76 ++++++++++++++++++++++++++++++++++
 tools/help_format.py          | 17 ++++++++
 tools/new_help.py             | 80 ++++++++++++++++++++++++++++++++++++
 6 files changed, 269 insertions(+), 6 deletions(-)
```

## 1. What changed

Added the generator, staged and history checkers, and shared help format. The Make target calls the generator. The pre-commit help hook now checks content in the Git index. The updated index links all help files by filename.

## 2. Why

SE-5 requires evidence for every change. Counting filenames alone allows an empty template to pass. Checking the working tree could approve edits left unstaged. Git index and commit reads make the check match the candidate tree reviewers receive.

## 3. How it works

Stage the code, then run the generator with a commit type and slug. It numbers the help file within the UTC date and records the staged diff summary. Fill each section and stage the help file and index. The checker enumerates non-merge commits, reads added help blobs, validates filenames, and checks each numbered section for completed content.

## 4. How it was verified

Run `make check`, `make build`, `python -m tools.check_help --staged` in the project virtual environment, and `python -m tools.new_help --check-index`. Tests cover unstaged edits, missing and duplicate files, invalid names, empty sections, index drift, and Git ranges containing a root commit.

## 5. Risks, edge cases, and what could break

Each date can contain 99 numbered entries. Two contributors can choose the same number independently and should regenerate their evidence after rebasing. The structural check checks presence and headings. Reviewers assess technical depth and correctness.

## 6. Rollback / how to revert safely

Revert the generator, shared format, index changes, and hook as one change. Preserve already written evidence. A later rollback still needs a new help file following the currently enforced format.

## 7. Traceability row

| Requirement | Issue | PR | Test | Skill | Brain note |
| --- | --- | --- | --- | --- | --- |
| SE-5, TQ-8 | [#29](https://github.com/Jdsb06/SELab_project/issues/29), [#24](https://github.com/Jdsb06/SELab_project/issues/24) | [Day 1 PR](https://github.com/Jdsb06/SELab_project/pulls?q=is%3Apr+head%3Afeat%2Fhelp-file-system) | tests/unit/test_help_files.py | local-check (Stage 2) | PENDING-HUMAN: Capture the help-file and traceability workflow. |

## 8. Suggested owner and Conventional Commit message

Suggested owner A can demonstrate the difference between checked-in content and unstaged edits. Commit message `feat(tools): generate and validate commit help`.
