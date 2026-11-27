# Local merchant payment guide

This guide covers EXT-1 through EXT-4 on the local ledger API. The dashboard,
payouts, webhook delivery, pagination/statements and request limiting remain
separate work. Read the [prerequisite contract](design/merchant-prerequisites.md)
for the detailed state, fee and reservation rules.

## Setup and activation

Run `make setup`, `make check` and `make build` with Python 3.12. Use a fresh
system temporary directory for demo funding. In one terminal:

```sh
export LEDGER_DATABASE="$(mktemp -d)/ledger.sqlite"
export LEDGER_ENV=demo ALLOW_SEEDING=true
export LEDGER_EXTENSIONS=merchants,payments,fees,refunds
export LEDGER_PLATFORM_FEE_BPS=250
LEDGER_ADMIN_KEY=$(.venv/bin/python -c 'import secrets; print(secrets.token_urlsafe(32))')
LEDGER_MERCHANT_KEY=$(.venv/bin/python -c 'import secrets; print("mk_" + secrets.token_urlsafe(32))')
export LEDGER_ADMIN_KEY LEDGER_MERCHANT_KEY
.venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 &
merchant_server_pid=$!
curl --retry 15 --retry-connrefused --retry-delay 1 -fsS http://127.0.0.1:8000/health
.venv/bin/python -m app.merchant_cli provision --name 'Demo shop' --currency INR
```

The last command returns merchant_id, account_id and key_id, with no key or
hash. Copy its metadata into the next script's `merchant_id` and `account_id`.
Keep the same terminal environment. Do not enable shell tracing or print key
variables. The simulated merchant account starts at zero; it cannot be funded
through a deposit route. Its credits come from captured payments.

## Terminal demonstration

Use the metadata returned above. Amounts are integer paise; 1000 is INR 10.00.
The seed CLI runs only for a new unused wallet in the disposable database.

```python
# Run with .venv/bin/python in the configured terminal.
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import httpx

merchant_id = "COPY_MERCHANT_ID"
account_id = "COPY_ACCOUNT_ID"
headers = {"X-API-Key": os.environ["LEDGER_MERCHANT_KEY"]}
with httpx.Client(base_url="http://127.0.0.1:8000", timeout=10) as client:

    def post(path, key, payload=None):
        response = client.post(
            path,
            headers={**headers, "Idempotency-Key": key},
            **({"json": payload} if payload is not None else {}),
        )
        response.raise_for_status()
        return response

    payer = client.post("/v1/wallets", json={"currency": "INR"}).json()["id"]
    recipient = client.post("/v1/wallets", json={"currency": "INR"}).json()["id"]
    subprocess.run(
        [sys.executable, "-m", "app.cli", "seed", "--wallet", payer, "--amount", "1000"],
        check=True,
        timeout=10,
    )
    intent = post(
        "/v1/payment-intents",
        "guide-create",
        {
            "merchant_account_id": account_id,
            "currency": "INR",
            "amount_minor": 600,
        },
    ).json()
    path = "/v1/payment-intents/" + intent["id"]
    post(path + "/confirm", "guide-confirm", {"payer_account_id": payer})

    # The ledger balance is still 1000, with 600 reserved and 400 available.
    def compete(index):
        return client.post(
            "/v1/transfers",
            headers={"Idempotency-Key": f"guide-race-{index}"},
            json={
                "source_account_id": payer,
                "destination_account_id": recipient,
                "currency": "INR",
                "amount_minor": 300,
            },
        ).status_code

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(compete, (1, 2))) == [201, 409]
    capture = post(path + "/capture", "guide-capture")
    assert post(path + "/capture", "guide-capture").content == capture.content
    refund = post(path + "/refunds", "guide-refund", {"amount_minor": 85})
    assert post(path + "/refunds", "guide-refund", {"amount_minor": 85}).content == refund.content
    conflict = client.post(
        path + "/refunds",
        headers={**headers, "Idempotency-Key": "guide-refund"},
        json={"amount_minor": 86},
    )
    assert conflict.status_code == 409
    report = client.get(
        "/v1/admin/reconciliation", headers={"X-Admin-Key": os.environ["LEDGER_ADMIN_KEY"]}
    ).json()
    assert report["status"] == "ok" and report["mismatches"] == []
    assert report["debit_totals"] == report["credit_totals"] == {"INR": 1985}
    assert client.get("/v1/wallets/" + payer).json()["balance"] == 185
    print(
        json.dumps(
            {
                "intent_id": intent["id"],
                "capture_id": capture.json()["id"],
                "refund_id": refund.json()["id"],
                "reconciliation": report["status"],
            }
        )
    )
```

The merchant has 500 paise and the platform retains 15. The payer has 185 and
the recipient has 300, conserving the initial 1000. Each key is for one specific
operation and payload. On an uncertain outcome or bounded 503 contention,
retry with the same key and payload. A different payload with that key is a
409 conflict. Do not repeat this whole demonstration against a used database
with fresh wallet IDs and the same creation key; start a new disposable run.

## Authorization and rejection reasons

Confirm reserves the full amount for 600 seconds. The payer's posted balance
stays unchanged until capture. Transfers, reversals and other authorizations
must respect available funds. Capture is full and once-only. Expired intents
return EXPIRED on inspection; capture returns 409 invalid_state. Cancel a
CREATED or unexpired AUTHORIZED intent to release its reservation.

Refunds append linked transactions to the original payer. A refund exceeding
the remaining capture is 409 refund_limit. A merchant without enough funds
gets 409 insufficient_funds. Platform fees are retained, so a gross refund
can require merchant funds from other captures. Read
`GET /v1/payment-intents/{id}/refunds` for linked transaction IDs, and inspect
any capture/refund with the core transaction endpoint.

Wrong or revoked merchant credentials return 401; another merchant's account
or intent returns 403. Malformed fields return 422. Errors are problem JSON
with a request ID. A reconciliation scan error is an error response, never
an ok report. No network provider or webhook worker is started by these modules.

## Rotation, revocation and disabling

Supply a newly generated key in LEDGER_MERCHANT_KEY, then rotate locally:

```sh
.venv/bin/python -m app.merchant_cli rotate --merchant MERCHANT_ID --key-id OLD_KEY_ID
.venv/bin/python -m app.merchant_cli revoke --merchant MERCHANT_ID --key-id KEY_ID
```

Rotation returns only new key metadata and revokes the old key atomically.
Do not reuse any previously provisioned raw key, including a revoked key.
Admin GET /v1/admin/api-keys?merchant_id=... lists metadata; admin DELETE of
an individual key is also available. There is no HTTP raw-key issuance action.

Stop the server with `kill "$merchant_server_pid"`. Restart it with
`LEDGER_EXTENSIONS=` to disable all extension routes (404) while keeping core
wallets, transfers, reversals and reconciliation. Existing unexpired holds
stay protected until expiry even while payment routes are off. To disable
fees only, enable merchants,payments,refunds; future fees are zero. Disabling
refunds does not remove committed refund history. Unknown modules and missing
dependencies fail startup. Preserve database backups before upgrades; do not
edit applied migrations or delete posted history to downgrade.

## Repeatable verification

```sh
make check
make build
.venv/bin/python -m pytest tests/e2e/test_merchant_workflow.py -q
.venv/bin/python -m tools.validate_skills --strict
.venv/bin/python -m tools.validate_brain --strict
```

The real HTTP test creates its own database, ports and ephemeral credentials,
starts/stops uvicorn, uses both local CLI tools, checks contention and exact
restart replay, and verifies the API with extensions disabled. It never uses
operator credentials or an existing ledger.
