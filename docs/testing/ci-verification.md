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
| release-rehearsal | PR, nightly and manual | Clone candidate into a temporary checkout, install dependencies, run gates and exercise the release dry run. |

The [test report](test-report.md) lists evidence from equivalent local
commands. On the hosted candidate, check each required job by commit and review
failure artifacts before approval. Compose and container gates need a Docker
runner. The final tag and release publishing remain human actions.
