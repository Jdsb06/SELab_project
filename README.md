# Financial Ledger and Digital Wallet API

The release 1.0 core supports wallets, demo seed funding, idempotent transfers,
transaction lookup, once-only reversals, and admin reconciliation. The API uses
a local SQLite WAL database.

## Setup

Install Python 3.12 and Make, then run:

```sh
make setup
make run
curl --fail --silent http://127.0.0.1:8000/health
```

The response is `{"status":"ok"}`. Use Ctrl+C to stop the server.

## Run the full core workflow

Use a fresh temporary directory and start the API in the same shell:

```sh
demo_dir=$(mktemp -d)
export LEDGER_DATABASE="$demo_dir/ledger.sqlite" LEDGER_ENV=demo ALLOW_SEEDING=true
LEDGER_ADMIN_KEY=$(.venv/bin/python -c 'import secrets; print(secrets.token_urlsafe(32))')
export LEDGER_ADMIN_KEY
.venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 >"$demo_dir/server.log" 2>&1 &
server_pid=$!
curl --retry 15 --retry-connrefused --retry-delay 1 -fsS http://127.0.0.1:8000/health
```

Create two wallets, seed 1000 paise to the sender, and transfer 250 paise:

```sh
new_wallet() {
  curl -fsS -H 'Content-Type: application/json' -d '{"currency":"INR"}' \
    http://127.0.0.1:8000/v1/wallets
}
sender=$(new_wallet | .venv/bin/python -c 'import json,sys; print(json.load(sys.stdin)["id"])')
recipient=$(new_wallet | .venv/bin/python -c 'import json,sys; print(json.load(sys.stdin)["id"])')
.venv/bin/python -m app.cli seed --wallet "$sender" --amount 1000

payload=$(printf '{"source_account_id":"%s","destination_account_id":"%s","currency":"INR","amount_minor":250}' "$sender" "$recipient")
transfer() {
  curl -fsS -H 'Content-Type: application/json' -H 'Idempotency-Key: demo-transfer-1' \
    -d "$payload" http://127.0.0.1:8000/v1/transfers
}
first=$(transfer)
test "$(transfer)" = "$first"
txn_id=$(printf '%s' "$first" | .venv/bin/python -c 'import json,sys; print(json.load(sys.stdin)["id"])')
curl -fsS "http://127.0.0.1:8000/v1/transactions/$txn_id"
curl -fsS -X POST -H 'Idempotency-Key: demo-reversal-1' \
  "http://127.0.0.1:8000/v1/transactions/$txn_id/reversal"
curl -fsS "http://127.0.0.1:8000/v1/wallets/$sender"
curl -fsS "http://127.0.0.1:8000/v1/wallets/$recipient"
curl -fsS -H "X-Admin-Key: $LEDGER_ADMIN_KEY" http://127.0.0.1:8000/v1/admin/reconciliation
kill "$server_pid"
```

The two transfer responses are identical. The reversal restores the balances to
1000 and 0 minor units. Reconciliation reports three committed transactions
with 1500 minor units on each side. Keep the same key only for a retry of the
same operation. Seed requires a new, unused wallet and an initialized database
under the system temporary directory.

Use `.venv/bin/python -m scripts.reconcile_cli --database PATH` to scan an
existing ledger with local file permissions. The default path comes from
`LEDGER_DATABASE`, falling back to `ledger.sqlite`. The command prints a JSON
report and exits 0 for a clean ledger or 1 for discrepancies. An incomplete
scan exits 2 and prints an error to stderr.

## Verification

Full verification includes the dashboard. Install Node.js 24, as used in CI,
then install the locked frontend dependencies after `make setup`:

```sh
make fe-setup
make check
make build
```

For a backend-only check on a machine with Python 3.12 and Make, run
`make lint type cov build` after `make setup`. `make test` runs pytest without
coverage reporting. `make cov` prints coverage and writes `coverage.xml`.
Use `.env.example` as a configuration reference. Keep local credentials in your
environment.

## Skills and test funding

Use `.venv/bin/python scripts/local_check.py` for the bounded build/test/server/
admin-fetch workflow; it uses a temporary database and generated ephemeral key,
then cleans up its server. It verifies the real reconciliation endpoint on a fresh ledger.
Use `.venv/bin/python skills/simulate-transfer/scripts/run.py` to run the live
transfer skill against a disposable database.

For manual smoke checks set `LEDGER_ADMIN_KEY` locally (no checked-in default),
start with `make run`, then fetch `/admin/reconciliation` using `X-Admin-Key`.
A local run defaults to `ledger.sqlite`. The Docker image uses
`/var/lib/ledger/ledger.sqlite`, writable by the non-root container user. Mount
a writable directory there when the database should outlive its container.
Use the [backup and restore runbook](docs/sqlite-backup-restore.md) for a
consistent snapshot and verified recovery.
Migration infrastructure (disposable file):

```sh
.venv/bin/python -c 'from app.providers.sqlite import SQLiteProvider; SQLiteProvider("/tmp/design.sqlite").initialize()'
```
SQLite must support STRICT tables (>=3.37); Python 3.12 CI provides it.

See [API/seed CLI design](docs/api/contract.md), [architecture](docs/design/architecture.md),
[data model](docs/design/data-model.md), [ADRs](docs/adr/0001-stack.md),
[development plan](docs/design/dev-plan.md) and [test plan](docs/testing/test-plan.md).
Root `openapi.yaml` covers all versioned routes and the reconciliation alias. See the [Day 3 traceability matrix](docs/testing/day-3-traceability.md).

`npm ci && npm run check:diagrams` renders all Mermaid diagrams to `dist/diagrams`.
Run `.venv/bin/python -m tools.validate_skills` and `-m tools.validate_brain` for
bootstrap checks; add `--strict` for human submission. The five skills are under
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

## Optional local merchant payments

EXT-1 through EXT-4 add local merchant provisioning, hashed scoped keys,
600-second authorization holds, atomic full capture with optional integer
fees, and linked partial/full refunds. Enable them explicitly with
`LEDGER_EXTENSIONS=merchants,payments,fees,refunds`; the default remains empty.
`LEDGER_PLATFORM_FEE_BPS` configures optional capture fees (0..10000).

Follow the [merchant guide](docs/user-guide-merchants.md) for local provisioning,
CLI-only demo funding, payment/replay/refund examples, credential rotation and
feature-off behavior. `make check` includes a real HTTP merchant workflow on a
fresh database. Optional feature flags add
[simulated payouts](docs/design/payout-settlement.md),
[account statements](docs/design/account-statements.md),
[webhook delivery](docs/design/webhook-delivery.md) and
[extension observability](docs/api/contract.md).

## Merchant dashboard (EXT-9)

Run `make fe-setup` and `make fe-build`, then start the API with
`EXT_DASHBOARD=true make run`. Open http://127.0.0.1:8000/app.
See the [annotated dashboard guide](docs/user-guide-dashboard.md) and
[browser demo script](docs/demo-script.md). `make check` includes frontend
lint, strict types, coverage, build and contract type drift. Use `make fe-e2e`
for browser tests. The dashboard and extension APIs default off. Enable the
feature flags for the panels you want to use. The
[Days 1–6 closeout](docs/reports/days-1-6-closeout.md) records verification
and the remaining team acceptance work.
