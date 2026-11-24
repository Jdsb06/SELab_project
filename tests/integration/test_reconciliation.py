import json
from contextlib import closing
from pathlib import Path
from sqlite3 import connect

import pytest
from fastapi.testclient import TestClient

from app.application.ledger import LedgerService, Transfer
from app.providers.sqlite import SQLiteProvider

ADMIN = {"X-Admin-Key": "local-demo-only"}


@pytest.fixture(autouse=True)
def use_admin_credential(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LEDGER_ADMIN_KEY", ADMIN["X-Admin-Key"])


def test_empty_reconciliation_and_credentials(
    ledger_http: tuple[TestClient, Path],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    client, _ = ledger_http
    assert client.get("/v1/admin/reconciliation").status_code == 401
    assert (
        client.get("/v1/admin/reconciliation", headers={"X-Admin-Key": "wrong"}).status_code == 401
    )
    assert (
        client.get("/v1/admin/reconciliation", headers=[(b"X-Admin-Key", b"\xe9")]).status_code
        == 401
    )
    response = client.get("/admin/reconciliation", headers=ADMIN)
    assert response.json() == {
        "status": "ok",
        "account_count": 0,
        "transaction_count": 0,
        "debit_totals": {},
        "credit_totals": {},
        "mismatches": [],
        "wallet_comparisons": [],
    }
    monkeypatch.delenv("LEDGER_ADMIN_KEY")
    assert client.get("/v1/admin/reconciliation", headers=ADMIN).status_code == 401


def test_reconcile_seed_transfer_reversal_and_empty_wallet(
    ledger_http: tuple[TestClient, Path],
) -> None:
    client, database = ledger_http
    ledger = LedgerService(SQLiteProvider(str(database)))
    source, target = [ledger.create_wallet("INR").id for _ in range(2)]
    empty = ledger.create_wallet("USD").id
    ledger.seed(source, 1_000)
    original = json.loads(ledger.transfer(Transfer(source, target, "INR", 250), "one").body)
    ledger.reverse(original["id"], "undo")
    response = client.get("/v1/admin/reconciliation", headers=ADMIN)
    assert response.status_code == 200
    report = response.json()
    assert report["status"] == "ok" and report["mismatches"] == []
    assert report["transaction_count"] == 3 and report["account_count"] == 4
    assert report["debit_totals"] == report["credit_totals"] == {"INR": 1_500}
    assert {row["wallet_id"]: row["ledger_balance"] for row in report["wallet_comparisons"]} == {
        source: 1_000,
        target: 0,
        empty: 0,
    }
    assert client.get("/admin/reconciliation", headers=ADMIN).json() == report


def test_reconciliation_reports_mismatches_without_repair(
    ledger_http: tuple[TestClient, Path],
) -> None:
    client, database = ledger_http
    ledger = LedgerService(SQLiteProvider(str(database)))
    wallet = ledger.create_wallet("INR").id
    seed = json.loads(ledger.seed(wallet, 100).body)["id"]
    with closing(connect(database, isolation_level=None)) as db:
        db.execute("UPDATE accounts SET balance=101 WHERE id=?", (wallet,))
        db.execute(
            "INSERT INTO entries(id,txn_id,account_id,currency,direction,amount_minor)"
            " VALUES (?,?,?,'INR','CREDIT',5)",
            ("extra", seed, wallet),
        )
        db.execute("INSERT INTO transactions(id,type,currency) VALUES('missing','TRANSFER','INR')")
    response = client.get("/v1/admin/reconciliation", headers=ADMIN)
    assert response.status_code == 200
    report = response.json()
    assert report["status"] == "mismatch"
    assert report["wallet_comparisons"] == [
        {
            "wallet_id": wallet,
            "currency": "INR",
            "stored_balance": 101,
            "ledger_balance": 105,
            "matches": False,
        }
    ]
    assert {(item["code"], item["txn_id"], item["wallet_id"]) for item in report["mismatches"]} == {
        ("unbalanced_transaction", seed, None),
        ("missing_entries", "missing", None),
        ("wallet_balance_mismatch", None, wallet),
    }
    assert ledger.wallet(wallet).balance == 101
    assert client.get("/v1/admin/reconciliation", headers=ADMIN).json() == report


def test_failed_scan_returns_redacted_problem(ledger_http: tuple[TestClient, Path]) -> None:
    client, database = ledger_http
    with closing(connect(database, isolation_level=None)) as db:
        db.execute("DROP TABLE entries")
    response = client.get("/v1/admin/reconciliation", headers=ADMIN)
    assert response.status_code == 500 and response.json()["code"] == "reconciliation_failed"
    assert response.headers["content-type"] == "application/problem+json"
    assert "no such table" not in response.text


def test_scan_keeps_exact_totals_beyond_one_int64(
    ledger_http: tuple[TestClient, Path],
) -> None:
    from app.domain.ledger import INT64_MAX

    client, database = ledger_http
    ledger = LedgerService(SQLiteProvider(str(database)))
    a, b = [ledger.create_wallet("USD").id for _ in range(2)]
    ledger.seed(a, INT64_MAX)
    ledger.transfer(Transfer(a, b, "USD", INT64_MAX), "max-amount")
    report = client.get("/v1/admin/reconciliation", headers=ADMIN).json()
    assert report["status"] == "ok"
    assert report["debit_totals"] == report["credit_totals"] == {"USD": 2 * INT64_MAX}


def test_scan_flags_cross_currency_and_orphan_postings(
    ledger_http: tuple[TestClient, Path],
) -> None:
    client, database = ledger_http
    wallet = LedgerService(SQLiteProvider(str(database))).create_wallet("INR").id
    with closing(connect(database, isolation_level=None)) as db:
        db.execute("PRAGMA foreign_keys=OFF")
        db.execute(
            "INSERT INTO entries(id,txn_id,account_id,currency,direction,amount_minor) "
            "VALUES ('orphan','missing',?,'USD','CREDIT',10)",
            (wallet,),
        )
    report = client.get("/v1/admin/reconciliation", headers=ADMIN).json()
    assert report["status"] == "mismatch"
    assert {item["code"] for item in report["mismatches"]} == {
        "posting_account_mismatch",
        "posting_transaction_mismatch",
        "unbalanced_transaction",
    }
