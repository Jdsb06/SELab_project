# Merchant dashboard guide

The dashboard is served by the API at `/app`. Credentials are held in memory
and disappear on reload. All financial actions call documented endpoints.
Funding remains a terminal-only demo operation.

## Start from a clean checkout

Use Python 3.12 and Node 24. From the reviewed dependency stack:

```sh
make setup
make fe-setup
make fe-build
export LEDGER_DATABASE="$(mktemp -d)/ledger.sqlite"
export LEDGER_ENV=demo ALLOW_SEEDING=true
export LEDGER_EXTENSIONS=merchants,payments,fees,refunds
export EXT_DASHBOARD=true
make run
```

Open http://127.0.0.1:8000/app. Configure your own admin key in the server's
environment before starting it, then enter it under Credentials for
reconciliation. Provision a merchant locally using the
[merchant guide](user-guide-merchants.md) and enter its merchant key for
payment operations. Never put keys in frontend environment variables or files.

## Wallets and funding

![Wallet page](images/dashboard/Wallets-chromium.png)

Annotations: the left sidebar switches pages; Credentials in the top right
holds keys in memory. Open a wallet creates an actual zero-balance wallet.
Inspect balance displays exact minor units as INR paise or USD cents. The
terminal hint uses the newly created ID; copy it into the configured terminal
against the same disposable database. Only new unused wallets may be seeded.
There is no funding HTTP action.

## Transfer correctness

![Transfer controls](images/dashboard/Transfers-chromium.png)

Annotations: enter source and destination wallet IDs, currency and major-unit
amount (for example 2.50). The parser rejects more than two decimal places,
zero/negative amounts, scientific notation and amounts exceeding the safe
browser integer limit. Transfer generates and displays its idempotency key.
Retry with same key preserves the exact submitted payload and displays the
same transaction. Changed amount reuse sends one extra minor unit with the
same key and displays the conflict. The concurrency button uses two fresh
keys and displays both actual results. It spends real simulated funds.

For exactly one concurrent success, the source's available funds must cover
one additional transfer but not two. The automated browser scenario seeds
1000, transfers 200, then 300, leaving 500 before racing two 300 transfers.

## Ledger and reconciliation

![Ledger inspection](images/dashboard/Ledger-chromium.png)

Annotations: look up a committed transaction to inspect immutable entries,
then follow original/reversal links. Reverse opens an explicit confirmation.
Already-reversed and insufficient-funds errors remain visible. Enable `history`
to load a wallet statement with the admin key or an owned merchant account
statement with the merchant key. Filter by transaction type and UTC date range.
Each row includes the signed change and balance after the booking. Use Next
page to continue the same query.

![Reconciliation controls](images/dashboard/Reconciliation-chromium.png)

Annotations: enter the admin key and run a consistent snapshot. PASS requires
an explicit `status=ok` response. Discrepancies display FAIL and their records;
request errors clear old results and never display a pass. Totals are formatted
without floating arithmetic. Request errors include correlation and retry hints.

## Payments, payouts and webhooks

![Payment lifecycle](images/dashboard/Payments-chromium.png)

Annotations: create an intent using a merchant-owned account; confirm reserves
the payer's funds for 600 seconds; capture posts once. Inspect fetches current
state. Cancel releases an uncaptured live authorization. Refund appends a new
transaction to the original payer. Fees are retained and a merchant must cover
the gross requested refund. Load merchant shows the owned account balances.

For payouts, enable the `payouts` extension alongside `merchants`. Enter a merchant
account, currency and amount to request simulated settlement. Retry last payout
reuses the request and its idempotency key. Inspect payout loads the committed
state and ledger entries by ID with the same merchant credential.

Enable `webhooks` with `merchants`, configure the merchant signing secret and
run the outbox worker according to the [webhook contract](design/webhook-delivery.md).
Load deliveries to see the recent merchant-owned records. Select a record
or enter its ID to inspect its status and attempts. Replay queues another
cycle with the same event ID. Retry an uncertain submission with the same
replay button, or explicitly start another replay for a later terminal cycle.

## Verification and disabling

```sh
make check
make fe-e2e
make build
```

Playwright uses a dedicated fresh temporary database and test-only fixtures
outside the shipped app, runs Chromium and Firefox, and captures screenshots.
Local Firefox currently fails before test execution because its profile cannot
be opened; the CI project is enabled and unskipped. Do not treat that as passing
browser acceptance. Backend and frontend coverage gates remain unchanged.

Restart with `EXT_DASHBOARD=false` to get 404 for `/app` and every asset; core
API routes remain available. With the flag true, a built bundle is required.
Docker builds it in a Node stage and serves it from the Python-only runtime.
