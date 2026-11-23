# Financial Ledger and Digital Wallet API

Team Bhole Chature's Stage 1 repository exposes `GET /health` for local and CI smoke tests.

## Setup

Install Python 3.12 and Make, then run:

```sh
make setup
make run
curl --fail --silent http://127.0.0.1:8000/health
```

The response is `{"status":"ok"}`. Use Ctrl+C to stop the server.

## Verification

```sh
make check
make build
```

`make test` runs pytest. `make cov` prints coverage and writes `coverage.xml`.
Use `.env.example` as a configuration reference. Keep local credentials in your environment.

## Skills and test funding

Stage 2 will document the seed-wallet CLI. The skills directory will hold the documented
team workflows and their evaluation criteria as each stage delivers them.

## Local Git checks

Install Gitleaks 8.x on PATH, then run `.venv/bin/pre-commit install`.
The hooks check formatting, lint, types, staged secrets, help files, and commit subjects.

## Requirements and team workflow

Read the [frozen SRS v1.1](docs/srs/Financial_Ledger_SRS_2.pdf), the
[extension amendment](docs/srs/SRS-1.2-amendment.md), and the
[traceability matrix](docs/traceability.md). The [contribution guide](CONTRIBUTING.md)
covers branches, hooks, PR review and releasing. Day 1 includes the human-guided
[brain-ingest skill](skills/brain-ingest/SKILL.md) and its
[Stage 1 evaluation record](docs/testing/stage-1-skill-evaluation.md).
