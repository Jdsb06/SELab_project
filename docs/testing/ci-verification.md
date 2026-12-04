# Day 1 CI verification

For a pull request, open its **Checks** tab and look for the **CI** run for the
latest change. A branch push can start a separate CI run. The repository's
**Actions** tab shows the event and branch for each run.

The Python 3.12 job builds a wheel and uploads the coverage XML as
`coverage-python-3.12`. Keep the run link and coverage result with the PR's
verification evidence. Record any failed job with its exact command and output.

Run the equivalent Python, evidence and container checks locally from the
repository root.

```sh
make setup
make check
make build
actionlint
revision=$(bash scripts/ci-revision.sh)
.venv/bin/python -m tools.check_help --revision "$revision"
.venv/bin/python -m tools.commitlint --revision "$revision"
docker build --pull --tag financial-ledger:ci .
bash scripts/smoke-image.sh financial-ledger:ci
```

Skill and vault checks report pending human evidence as warnings in CI. Before
stage submission, run both validators with `--strict` and record the result in
the Stage 1 skill evaluation.

## Day 7 hardening

| Job | Trigger | Gate or evidence |
| --- | --- | --- |
| traceability | CI push, PR and dispatch | Read frozen SRS and amendment, reject missing and dead matrix links. |
| test | CI push, PR and dispatch | Keep 92% combined coverage and require 92% overall and 95% domain branch coverage. |
| ledger-stateful | PR, nightly and manual | Seed 703. PRs sample 100 sequences, nightly and manual sample 1,000. |
| ledger-soak | Nightly and manual | Twenty xdist repetitions with seeds 7001–7020 and twenty bounded process workloads. Persist JUnit and stress results. |
| domain-mutations | PR, nightly and manual | Mutate all domain source, require at least 80% killed, and keep score JSON. |
| endpoint-budgets | PR, nightly and manual | Assert exact status and p95 budgets for health, wallet, transfer and reconciliation. |
| fe-e2e | Frontend push and PR | Playwright on Chromium, Firefox and WebKit, with video and trace on failure. |
| compose-demo | Frontend push and PR | Start the image and disposable dashboard fixture, run both skill commands, and exercise the full dashboard. |
| release-rehearsal | PR, nightly and manual | Clone the candidate, check its tag-triggered commit history, and run the tests, skills and release dry run. |

The [test report](test-report.md) lists evidence from equivalent local
commands. On the hosted candidate, check each required job by commit and review
failure artifacts before approval. Compose and container gates need a Docker
runner. The final tag and release publishing remain human actions.

## Release tag history

A release tag checks commit history from the first indexed help file. The two
December 4 web edits recorded in [PR #106](https://github.com/Jdsb06/SELab_project/pull/106)
have immutable subjects and no help file in their original commits. For the
tag's full-history audit, the validators log those two exact SHAs as historical
exceptions. The current index and every other commit in the audit still have
to pass. PR checks, branch push checks and local commit hooks use the standard
rules.

To verify the candidate locally before tagging, use the
[clean-clone release rehearsal](../../scripts/rehearse-release.sh). For the
history checks alone, run the following from a candidate checkout after
`make setup`.

```sh
revision=$(GITHUB_REF=refs/tags/v1.0.0 PR_BASE_SHA= PR_HEAD_SHA= bash scripts/ci-revision.sh)
.venv/bin/python -m tools.check_help --revision "$revision" --release-history
.venv/bin/python -m tools.new_help --check-index
.venv/bin/python -m tools.commitlint --revision "$revision" --release-history
```

After publication, a newer commit that still uses the released version
continues to run tag-history checks, build, tests and skills. The rehearsal
reports the existing tag and leaves its dry run to the tagged commit or a new
version. It requires the published tag to be an ancestor of the candidate.
