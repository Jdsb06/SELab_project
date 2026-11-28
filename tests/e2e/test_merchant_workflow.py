"""EXT-1..4 over real HTTP, a fresh temporary database and local CLI tools."""

import json
import os
import secrets
import subprocess
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

import httpx

from scripts.local_check import free_port, stop_server, wait_for_health


@contextmanager
def server(env: dict[str, str]) -> Iterator[httpx.Client]:
    port = free_port()
    process = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "app.main:app",
            "--host",
            "127.0.0.1",
            "--port",
            str(port),
            "--no-access-log",
        ],
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        wait_for_health(process, port)
        with httpx.Client(base_url=f"http://127.0.0.1:{port}", timeout=5) as client:
            yield client
    finally:
        stop_server(process)


def test_real_merchant_payment_and_restart(tmp_path: Path) -> None:
    from concurrent.futures import ThreadPoolExecutor

    key = "mk_" + secrets.token_urlsafe(32)
    admin = secrets.token_urlsafe(32)
    env = {
        **os.environ,
        "LEDGER_DATABASE": str(tmp_path / "real.sqlite"),
        "LEDGER_ENV": "demo",
        "ALLOW_SEEDING": "true",
        "LEDGER_EXTENSIONS": "merchants,payments,fees,refunds",
        "LEDGER_PLATFORM_FEE_BPS": "250",
        "LEDGER_ADMIN_KEY": admin,
        "LEDGER_MERCHANT_KEY": key,
    }
    with server(env) as client:
        provision = subprocess.run(
            [
                sys.executable,
                "-m",
                "app.merchant_cli",
                "provision",
                "--name",
                "HTTP shop",
                "--currency",
                "INR",
            ],
            env=env,
            capture_output=True,
            text=True,
            check=True,
            timeout=10,
        )
        assert key not in provision.stdout + provision.stderr
        merchant = json.loads(provision.stdout)
        payer = client.post("/v1/wallets", json={"currency": "INR"}).json()["id"]
        receiver = client.post("/v1/wallets", json={"currency": "INR"}).json()["id"]
        subprocess.run(
            [sys.executable, "-m", "app.cli", "seed", "--wallet", payer, "--amount", "1000"],
            env=env,
            capture_output=True,
            check=True,
            timeout=10,
        )
        headers = {"X-API-Key": key, "Idempotency-Key": "real-create"}
        created = client.post(
            "/v1/payment-intents",
            headers=headers,
            json={
                "merchant_account_id": merchant["account_id"],
                "currency": "INR",
                "amount_minor": 600,
            },
        )
        assert created.status_code == 201
        path = "/v1/payment-intents/" + created.json()["id"]
        assert (
            client.post(
                path + "/confirm",
                headers={**headers, "Idempotency-Key": "real-confirm"},
                json={"payer_account_id": payer},
            ).status_code
            == 201
        )

        def compete(index: int) -> int:
            return client.post(
                "/v1/transfers",
                headers={"Idempotency-Key": f"real-race-{index}"},
                json={
                    "source_account_id": payer,
                    "destination_account_id": receiver,
                    "currency": "INR",
                    "amount_minor": 300,
                },
            ).status_code

        with ThreadPoolExecutor(max_workers=2) as pool:
            assert sorted(
                f.result(timeout=10) for f in [pool.submit(compete, i) for i in range(2)]
            ) == [201, 409]
        capture_headers = {**headers, "Idempotency-Key": "real-capture"}
        capture = client.post(path + "/capture", headers=capture_headers)
        assert capture.status_code == 201
        assert client.post(path + "/capture", headers=capture_headers).content == capture.content
        capture_id = capture.json()["id"]
        metadata = client.get(path, headers=headers).json()
        assert metadata["fee_minor"] == 15 and metadata["capture_txn_id"] == capture_id
        refund_headers = {**headers, "Idempotency-Key": "real-refund"}
        refund = client.post(path + "/refunds", headers=refund_headers, json={"amount_minor": 85})
        assert refund.status_code == 201
        assert (
            client.post(
                path + "/refunds", headers=refund_headers, json={"amount_minor": 85}
            ).content
            == refund.content
        )
        assert (
            client.post(
                path + "/refunds", headers=refund_headers, json={"amount_minor": 86}
            ).json()["code"]
            == "idempotency_conflict"
        )
        assert client.get(path + "/refunds", headers=headers).json() == [refund.json()["id"]]
        assert client.get("/v1/transactions/" + capture_id).status_code == 404
        assert client.get(path, headers=headers).json()["capture_txn_id"] == capture_id
        report = client.get("/v1/admin/reconciliation", headers={"X-Admin-Key": admin}).json()
        assert report["status"] == "ok" and report["mismatches"] == []
        assert report["debit_totals"] == report["credit_totals"] == {"INR": 1985}
        assert client.get("/v1/wallets/" + payer).json()["balance"] == 185
    with server(env) as client:
        assert client.post(path + "/capture", headers=capture_headers).content == capture.content
        assert (
            client.post(
                path + "/refunds", headers=refund_headers, json={"amount_minor": 85}
            ).content
            == refund.content
        )
    with server({**env, "LEDGER_EXTENSIONS": ""}) as client:
        assert client.get(path, headers=headers).status_code == 404
        assert client.get("/v1/wallets/" + payer).json()["balance"] == 185
        assert (
            client.get("/v1/admin/reconciliation", headers={"X-Admin-Key": admin}).json()["status"]
            == "ok"
        )
