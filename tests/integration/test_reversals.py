import json
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from sqlite3 import connect
from threading import Barrier
from typing import cast

import pytest
from fastapi.testclient import TestClient
from httpx import Response

from app.application.ledger import LedgerService, Transfer
from app.providers.sqlite import SQLiteProvider


def _fund(database: Path) -> tuple[LedgerService, str, str, str]:
    ledger = LedgerService(SQLiteProvider(str(database)))
    source = ledger.create_wallet("INR").id
    target = ledger.create_wallet("INR").id
    seed = json.loads(ledger.seed(source, 1_000).body)["id"]
    return ledger, source, target, seed


def _reverse(
    client: TestClient, txn_id: str, key: str, reason: str = "Customer correction"
) -> Response:
    response = client.post(
        f"/v1/transactions/{txn_id}/reversal",
        json={"reason": reason},
        headers={"Idempotency-Key": key},
    )
    return cast(Response, response)


def test_read_reverse_and_replay_preserve_original(ledger_http: tuple[TestClient, Path]) -> None:
    client, database = ledger_http
    ledger, source, target, _ = _fund(database)
    original = json.loads(ledger.transfer(Transfer(source, target, "INR", 250), "transfer").body)
    lookup = client.get(f"/v1/transactions/{original['id']}")
    assert lookup.status_code == 200 and lookup.json() == original
    first = _reverse(client, original["id"], "reverse")
    assert first.status_code == 201
    compensation = first.json()
    assert compensation["type"] == "REVERSAL"
    assert compensation["reversal_of"] == original["id"]
    assert compensation["entries"] == [
        {**entry, "direction": "CREDIT" if entry["direction"] == "DEBIT" else "DEBIT"}
        for entry in original["entries"]
    ]
    assert _reverse(client, original["id"], "reverse").content == first.content
    conflict = _reverse(client, original["id"], "reverse", "Different reason")
    assert (conflict.status_code, conflict.json()["code"]) == (409, "idempotency_conflict")
    repeat = _reverse(client, original["id"], "other")
    assert (repeat.status_code, repeat.json()["code"]) == (409, "already_reversed")
    reverse_reversal = _reverse(client, compensation["id"], "reverse-the-reversal")
    assert reverse_reversal.status_code == 422
    assert client.get(f"/v1/transactions/{original['id']}").json() == {
        **original,
        "reversed_by": compensation["id"],
    }
    assert client.get(f"/v1/transactions/{compensation['id']}").json() == compensation
    assert ledger.wallet(source).balance == 1_000 and ledger.wallet(target).balance == 0


def test_spent_seed_can_be_reversed_only_after_replenishment(
    ledger_http: tuple[TestClient, Path],
) -> None:
    client, database = ledger_http
    ledger, source, target, seed = _fund(database)
    ledger.transfer(Transfer(source, target, "INR", 1), "out")
    failed = _reverse(client, seed, "seed-reversal")
    assert (failed.status_code, failed.json()["code"]) == (409, "insufficient_funds")
    assert client.get(f"/v1/transactions/{seed}").json()["reversed_by"] is None
    assert ledger.wallet(source).balance == 999
    ledger.transfer(Transfer(target, source, "INR", 1), "back")
    assert _reverse(client, seed, "seed-reversal").status_code == 201
    assert ledger.wallet(source).balance == 0
    with closing(connect(database)) as db:
        assert db.execute(
            "SELECT balance FROM accounts WHERE kind='SYSTEM_FUNDING'"
        ).fetchone() == (0,)


@pytest.mark.parametrize(
    "keys,expected", [(("race-one", "race-two"), [201, 409]), (("same", "same"), [201, 201])]
)
def test_parallel_reversal_and_missing_or_invalid_inputs(
    ledger_http: tuple[TestClient, Path], keys: tuple[str, str], expected: list[int]
) -> None:
    client, database = ledger_http
    ledger, _, _, seed = _fund(database)
    assert client.get("/v1/transactions/missing").status_code == 404
    assert client.get("/v1/transactions/not.valid").status_code == 422
    assert _reverse(client, "missing", "test").status_code == 404
    assert _reverse(client, seed, " ").status_code == 422
    assert client.post(f"/v1/transactions/{seed}/reversal", json={}).status_code == 422
    start = Barrier(2)

    def run(key: str) -> Response:
        start.wait(timeout=5)
        return _reverse(client, seed, key)

    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(run, key) for key in keys]
        responses = [future.result(timeout=10) for future in futures]
    assert sorted(response.status_code for response in responses) == expected
    if keys[0] == keys[1]:
        assert responses[0].content == responses[1].content
    original = ledger.transaction(seed)
    assert original["reversed_by"]
    with closing(connect(database)) as db:
        assert db.execute("SELECT COUNT(*) FROM transactions WHERE type='REVERSAL'").fetchone() == (
            1,
        )
        assert db.execute("SELECT COUNT(*) FROM events WHERE type='REVERSAL'").fetchone() == (1,)


@pytest.mark.parametrize("fail_on", ["INSERT ON events", "UPDATE ON idempotency_keys"])
def test_injected_reversal_failure_rolls_back_everything(
    ledger_http: tuple[TestClient, Path],
    fail_on: str,
) -> None:
    client, database = ledger_http
    ledger, source, _, seed = _fund(database)
    with closing(connect(database, isolation_level=None)) as db:
        db.execute(
            f"CREATE TRIGGER reversal_probe BEFORE {fail_on} "
            "BEGIN SELECT RAISE(ABORT,'reversal probe'); END"
        )
        response = _reverse(client, seed, "recoverable")
        assert response.status_code == 500
        assert db.execute("SELECT COUNT(*) FROM transactions").fetchone() == (1,)
        assert db.execute("SELECT COUNT(*) FROM entries").fetchone() == (2,)
        assert db.execute("SELECT COUNT(*) FROM idempotency_keys").fetchone() == (0,)
        assert db.execute("SELECT COUNT(*) FROM events").fetchone() == (1,)
        assert ledger.wallet(source).balance == 1_000
        db.execute("DROP TRIGGER reversal_probe")
    assert _reverse(client, seed, "recoverable").status_code == 201
