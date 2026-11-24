import json
import os
import subprocess
import sys
from contextlib import closing
from pathlib import Path
from sqlite3 import connect

import pytest
from fastapi.testclient import TestClient

from app.main import app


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

    seed = subprocess.run(
        [sys.executable, "-m", "app.cli", "seed", "--wallet", source["id"], "--amount", "1000"],
        capture_output=True,
        text=True,
        check=True,
        timeout=10,
        env={**os.environ, "LEDGER_ENV": "demo", "ALLOW_SEEDING": "true"},
    )
    assert json.loads(seed.stdout)["type"] == "SEED"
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
