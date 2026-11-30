---
title: Protected Branches and Release Evidence
type: research
created: 2026-11-24
requirements: [SE-5, SB-5, NFR-6]
sources:
  - "https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches"
  - "https://docs.github.com/en/actions"
  - "https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases"
---

# Protected Branches and Release Evidence

## Research question

Why should our team require reviewed pull requests and verifiable checks before merging ledger changes into `main`? How can we demonstrate what was included in a release?


## Why our team protects `main`

I’d protect `main` by requiring a teammate’s approval and passing CI checks before merging. CI can pass even if my changes miss the problem the PR was opened to solve. If I push a change that alters the diff after approval, dismissing stale approvals means a teammate has to review the updated code. Blocking force-pushes keeps someone from accidentally moving `main` back to an older commit and dropping reviewed changes from its history. [GitHub branch protection documentation](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)

## My example from our team workflow

For PR #87, I’d link the merged PR so someone can see who reviewed it and who merged it. I’d also link the CI run for `aba5640`, the commit created on `main` by the merge. The workflow file defines the checks, and the run shows which checks actually passed on the merged code. [PR #87](https://github.com/Jdsb06/SELab_project/pull/87) · [Backend CI run](https://github.com/Jdsb06/SELab_project/actions/runs/46154543850) · [GitHub Actions run history documentation](https://docs.github.com/en/actions/how-tos/monitor-workflows/view-workflow-run-history)

## Why release evidence matters

For a release, I’d record the version tag, the commit SHA, and the release page where people can read what changed and download the build. If we tagged `aba5640` as `v1.0.0`, the tag would still identify that commit after more fixes and features land on `main`. A teammate can use the SHA to match the release to the code that was tested. [GitHub Releases documentation](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases)

To trace an individual requirement, I’d link the issue, the PR that addresses it, and the test that verifies the behavior. For example, someone checking that a transfer retry leaves both balances unchanged can follow FR-2 from the issue through the Day 3 PR to the replay test. [FR-2, issue #2](https://github.com/Jdsb06/SELab_project/issues/2) · [Day 3 ledger core, PR #61](https://github.com/Jdsb06/SELab_project/pull/61) · [Transfer replay test](https://github.com/Jdsb06/SELab_project/blob/af36960/tests/e2e/test_wallet_workflows.py#L14) · [[resources/transfer-idempotency]]

## Related requirements

- SE-5 — Traceability
- SB-5 — Human review of brain changes
