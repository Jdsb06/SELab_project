import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from sqlite3 import connect
from threading import Barrier

import pytest
from fastapi.testclient import TestClient
from httpx import Response

from app.main import app


def seed_wallet(wallet_id: str, amount: int) -> str:
    result = subprocess.run(
        [sys.executable, "-m", "app.cli", "seed", "--wallet", wallet_id, "--amount", str(amount)],
        capture_output=True,
        text=True,
        check=True,
        timeout=10,
        env={**os.environ, "LEDGER_ENV": "demo", "ALLOW_SEEDING": "true"},
    )
    seed = json.loads(result.stdout)
    assert seed["type"] == "SEED"
    seed_id: str = seed["id"]
    return seed_id


def test_core_fr1_to_fr5_workflow(
    ledger_http: tuple[TestClient, Path], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("LEDGER_ADMIN_KEY", "disposable-e2e")
    client, database = ledger_http
    alice = client.post("/v1/wallets", json={"currency": "INR"})
    assert alice.status_code == 201
    assert alice.headers["X-Request-ID"].startswith("req_")
    source = alice.json()
    bob = client.post("/v1/wallets", json={"currency": "INR", "user_id": source["user_id"]}).json()
    assert bob["user_id"] == source["user_id"] and bob["balance"] == 0
    assert client.get(f"/v1/wallets/{source['id']}").json() == source

    seed_id = seed_wallet(source["id"], 1_000)
    payload = {
        "source_account_id": source["id"],
        "destination_account_id": bob["id"],
        "amount_minor": 250,
        "currency": "INR",
    }
    headers = {"Idempotency-Key": "workflow-key"}
    original = client.post("/v1/transfers", json=payload, headers=headers)
    assert original.status_code == 201
    assert original.json()["entries"] == [
        {"account_id": source["id"], "direction": "DEBIT", "amount_minor": 250},
        {"account_id": bob["id"], "direction": "CREDIT", "amount_minor": 250},
    ]
    with TestClient(app) as restarted:
        replay = restarted.post(
            "/v1/transfers", json=dict(reversed(tuple(payload.items()))), headers=headers
        )
        assert replay.status_code == original.status_code and replay.content == original.content
        conflict = restarted.post(
            "/v1/transfers", json={**payload, "amount_minor": 251}, headers=headers
        )
        assert conflict.status_code == 409 and conflict.json()["code"] == "idempotency_conflict"
        assert restarted.get(f"/v1/wallets/{source['id']}").json()["balance"] == 750
        assert restarted.get(f"/v1/wallets/{bob['id']}").json()["balance"] == 250
        spent_seed = restarted.post(
            f"/v1/transactions/{seed_id}/reversal",
            headers={"Idempotency-Key": "workflow-spent-funding"},
        )
        assert spent_seed.status_code == 409
        assert spent_seed.json()["code"] == "insufficient_funds"
        assert restarted.get(f"/v1/transactions/{seed_id}").json()["reversed_by"] is None
        txn_id = original.json()["id"]
        assert restarted.get(f"/v1/transactions/{txn_id}").json() == original.json()
        correction = restarted.post(
            f"/v1/transactions/{txn_id}/reversal",
            headers={"Idempotency-Key": "workflow-reversal"},
        )
        assert correction.status_code == 201
        reversal = correction.json()
        assert reversal["reversal_of"] == txn_id
        assert restarted.get(f"/v1/transactions/{txn_id}").json()["reversed_by"] == reversal["id"]
        assert (
            restarted.post("/v1/transfers", json=payload, headers=headers).content
            == original.content
        )
        assert restarted.get(f"/v1/wallets/{source['id']}").json()["balance"] == 1_000
        assert restarted.get(f"/v1/wallets/{bob['id']}").json()["balance"] == 0
        report = restarted.get(
            "/v1/admin/reconciliation", headers={"X-Admin-Key": "disposable-e2e"}
        ).json()
        assert report["status"] == "ok" and report["transaction_count"] == 3
        assert report["debit_totals"] == report["credit_totals"] == {"INR": 1_500}
        assert report["mismatches"] == []
    with closing(connect(database)) as connection:
        assert connection.execute("SELECT count(*) FROM transactions").fetchone() == (3,)
        assert connection.execute("SELECT count(*) FROM entries").fetchone() == (6,)
        assert connection.execute("SELECT count(*) FROM events").fetchone() == (3,)
        assert connection.execute("SELECT count(*) FROM idempotency_keys").fetchone() == (2,)


def test_competing_http_transfers_commit_one_complete_effect(
    ledger_http: tuple[TestClient, Path], monkeypatch: pytest.MonkeyPatch
) -> None:
    admin = "disposable-e2e"
    monkeypatch.setenv("LEDGER_ADMIN_KEY", admin)
    client, _ = ledger_http
    wallets = [client.post("/v1/wallets", json={"currency": "USD"}) for _ in range(2)]
    assert all(response.status_code == 201 for response in wallets)
    source, target = (response.json()["id"] for response in wallets)
    seed_wallet(source, 100)
    payload = {
        "source_account_id": source,
        "destination_account_id": target,
        "currency": "USD",
        "amount_minor": 80,
    }
    start = Barrier(2)

    def transfer(key: str) -> Response:
        start.wait(timeout=5)
        response: Response = client.post(
            "/v1/transfers", json=payload, headers={"Idempotency-Key": key}
        )
        return response

    with ThreadPoolExecutor(max_workers=2) as executor:
        pending = [executor.submit(transfer, key) for key in ("compete-one", "compete-two")]
        winner, rejected = sorted(
            (request.result(timeout=10) for request in pending),
            key=lambda result: result.status_code,
        )
    assert winner.status_code == 201
    assert rejected.status_code == 409 and rejected.json()["code"] == "insufficient_funds"
    assert client.get(f"/v1/transactions/{winner.json()['id']}").json() == winner.json()
    assert client.get(f"/v1/wallets/{source}").json()["balance"] == 20
    assert client.get(f"/v1/wallets/{target}").json()["balance"] == 80

    response = client.get("/v1/admin/reconciliation", headers={"X-Admin-Key": admin})
    assert response.status_code == 200
    report = response.json()
    assert report["status"] == "ok" and report["transaction_count"] == 2
    assert report["debit_totals"] == report["credit_totals"] == {"USD": 180}
