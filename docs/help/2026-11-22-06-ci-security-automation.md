# Security automation

```text
.github/CODEOWNERS                                 | 14 +++++++++
 .github/ISSUE_TEMPLATE/bug.md                      | 19 ++++++++++++
 .../ISSUE_TEMPLATE/defect-with-regression-test.md  | 19 ++++++++++++
 .github/ISSUE_TEMPLATE/feature.md                  | 19 ++++++++++++
 .github/ISSUE_TEMPLATE/task.md                     | 18 +++++++++++
 .github/dependabot.yml                             | 24 +++++++++++++++
 .github/pull_request_template.md                   | 27 +++++++++++++++++
 .github/workflows/codeql.yml                       | 35 ++++++++++++++++++++++
 8 files changed, 175 insertions(+)
```

## 1. What changed

Added a CodeQL workflow for Python, Dependabot for Python packages, Actions and Docker, and a CODEOWNERS file using the four supplied handles. Added a PR template and feature, bug, regression-defect, and engineering task templates.

## 2. Why

NFR-3 and SRS §6.4 call for security checks and human oversight. Code owners surface the relevant teammates and templates preserve review evidence for SE-5 and TQ-8. CodeQL is eligible only on supported repositories, so this workflow uses a repository variable to opt an eligible private repository into the advanced setup.

## 3. How it works

Dependabot proposes version changes, which enter the human review flow and must comply with the same help-file policy. The PR form prompts for linked requirements, verification and AI disclosure. CODEOWNERS maps changed paths to reviewers with explicit access. CodeQL gets the only security-events write permission and analyzes the Python source.

## 4. How it was verified

Run `actionlint`, `make check`, and `make build`. Compare CODEOWNERS entries with the supplied team mapping and check that each GitHub issue template exposes its required fields. On GitHub, the expected result is a submitted CodeQL analysis on an eligible enabled repository.

## 5. Risks, edge cases, and what could break

CODEOWNERS needs the target branch to contain the file and each listed person to have write access. Dependabot will initially fail the help-file gate until a team member prepares a compliant commit. Private repository CodeQL availability depends on the account and repository settings.

## 6. Rollback / how to revert safely

Revert the workflow and templates in a reviewed PR. Update repository settings if CodeQL was explicitly enabled for this workflow. Preserve existing review and defect evidence.

## 7. Traceability row

| Requirement | Issue | PR | Test | Skill | Brain note |
| --- | --- | --- | --- | --- | --- |
| NFR-3, SE-5, TQ-8, SB-5 | [#8](https://github.com/Jdsb06/SELab_project/issues/8), [#29](https://github.com/Jdsb06/SELab_project/issues/29), [#24](https://github.com/Jdsb06/SELab_project/issues/24), [#36](https://github.com/Jdsb06/SELab_project/issues/36) | [Day 1 PR](https://github.com/Jdsb06/SELab_project/pulls?q=is%3Apr+head%3Aci%2Fsecurity-automation) | actionlint, GitHub policy checks | local-check (Stage 2) | PENDING-HUMAN: Record ownership, human review and dependency triage decisions. |

## 8. Suggested owner and Conventional Commit message

Suggested owner A can demonstrate owner matching and trace a defect report into a retained regression. Commit message `ci: add security automation and review templates`.
