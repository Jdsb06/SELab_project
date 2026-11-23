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
