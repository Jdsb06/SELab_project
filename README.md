# Financial Ledger and Digital Wallet API

Team Bhole Chature's Stage 2 baseline includes design, OpenAPI contracts, SQL
migrations and provider interfaces. Business routes return 501 until Day 3.
`GET /health` and authenticated empty reconciliation are design smoke fixtures.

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

Use `.venv/bin/python scripts/local_check.py` for the bounded build/test/server/
admin-fetch workflow; it uses a temporary database and generated ephemeral key,
then cleans up its server. It only verifies the empty design stub today.

For manual smoke checks set `LEDGER_ADMIN_KEY` locally (no checked-in default),
start with `make run`, then fetch `/admin/reconciliation` using `X-Admin-Key`.
`LEDGER_DATABASE` selects a local SQLite file (`ledger.sqlite` by design).
Migration infrastructure (disposable file):

```sh
.venv/bin/python -c 'from app.providers.sqlite import SQLiteProvider; SQLiteProvider("/tmp/design.sqlite").initialize()'
```
SQLite must support STRICT tables (>=3.37); Python 3.12 CI provides it.

See [API/seed CLI design](docs/api/contract.md), [architecture](docs/design/architecture.md),
[data model](docs/design/data-model.md), [ADRs](docs/adr/0001-stack.md),
[development plan](docs/design/dev-plan.md) and [test plan](docs/testing/test-plan.md).
The Day 3 seed launcher is specified there; it is not implemented in Stage 2.
Root `openapi.yaml` covers all versioned routes and the reconciliation alias.

`npm ci && npm run check:diagrams` renders all Mermaid diagrams to `dist/diagrams`.
Run `.venv/bin/python -m tools.validate_skills` and `-m tools.validate_brain` for
bootstrap checks; add `--strict` for human submission. The four skills are under
`skills/`, each with scripts and expected eval cases. Brain tools are read-only;
humans author notes/citations/logs and review changes through PRs.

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
