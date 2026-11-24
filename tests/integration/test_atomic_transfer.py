from contextlib import closing
from pathlib import Path
from sqlite3 import connect
from typing import Any

import pytest
from fastapi.testclient import TestClient

from app.application.ledger import TRANSFER_SCOPE, LedgerService, Transfer
from app.domain.ledger import INT64_MAX
from app.providers.sqlite import SQLiteProvider, immediate


def prepared(database: Path, balance: int = 100) -> tuple[LedgerService, dict[str, Any]]:
    ledger = LedgerService(SQLiteProvider(str(database)))
    source = ledger.create_wallet("INR")
    target = ledger.create_wallet("INR")
    ledger.seed(source.id, balance)
    return ledger, {
        "source_account_id": source.id,
        "destination_account_id": target.id,
        "currency": "INR",
        "amount_minor": 20,
    }


def counts(database: Path) -> tuple[tuple[int], ...]:
    with closing(connect(database)) as connection:
        return tuple(
            connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()
            for table in ("transactions", "entries", "idempotency_keys", "events")
        )


def test_db_failure_after_entries_rolls_back_and_key_is_retryable(
    ledger_http: tuple[TestClient, Path],
) -> None:
    client, database = ledger_http
    ledger, payload = prepared(database)
    before = counts(database)
    with closing(connect(database, isolation_level=None)) as connection:
        connection.execute(
            "CREATE TRIGGER rollback_probe BEFORE UPDATE ON accounts "
            "BEGIN SELECT RAISE(ABORT,'private rollback probe'); END"
        )
        headers = {"Idempotency-Key": "rollback-key"}
        failed = client.post("/v1/transfers", json=payload, headers=headers)
        assert failed.status_code == 500 and failed.json()["code"] == "internal_error"
        assert "private rollback probe" not in failed.text
        assert counts(database) == before
        assert ledger.wallet(payload["source_account_id"]).balance == 100
        assert ledger.wallet(payload["destination_account_id"]).balance == 0
        connection.execute("DROP TRIGGER rollback_probe")
    assert client.post("/v1/transfers", json=payload, headers=headers).status_code == 201


def test_persistent_in_flight_is_not_taken_over(
    ledger_http: tuple[TestClient, Path],
) -> None:
    client, database = ledger_http
    _, payload = prepared(database)
    with closing(connect(database)) as connection, connection:
        connection.execute(
            "INSERT INTO idempotency_keys (key,scope,request_hash,status) VALUES (?,?,?,'IN_FLIGHT')",
            ("old-key", TRANSFER_SCOPE, Transfer(**payload).fingerprint()),
        )
    before = counts(database)
    response = client.post("/v1/transfers", json=payload, headers={"Idempotency-Key": "old-key"})
    assert response.status_code == 409 and response.json()["code"] == "in_flight"
    assert response.headers["Retry-After"] == "1"
    assert counts(database) == before


def test_credit_overflow_rolls_back(ledger_http: tuple[TestClient, Path]) -> None:
    client, database = ledger_http
    ledger, payload = prepared(database, INT64_MAX)
    donor = ledger.create_wallet("INR")
    ledger.seed(donor.id, 1)
    original = payload["source_account_id"]
    before = counts(database)
    response = client.post(
        "/v1/transfers",
        headers={"Idempotency-Key": "credit-overflow"},
        json={
            **payload,
            "source_account_id": donor.id,
            "destination_account_id": original,
            "amount_minor": 1,
        },
    )
    assert response.status_code == 422
    assert counts(database) == before
    assert ledger.wallet(donor.id).balance == 1
    assert ledger.wallet(original).balance == INT64_MAX


def test_busy_maps_to_retryable_503(
    ledger_http: tuple[TestClient, Path],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from app.main import app

    client, database = ledger_http
    _, payload = prepared(database)
    provider = SQLiteProvider(str(database), busy_timeout_ms=30)
    monkeypatch.setattr(app.state.ledger, "provider", provider)
    with closing(provider.connect()) as writer, immediate(writer):
        response = client.post("/v1/transfers", json=payload, headers={"Idempotency-Key": "busy"})
        assert response.status_code == 503 and response.json()["code"] == "database_busy"
        assert response.headers["Retry-After"] == "1"
    assert (
        client.post("/v1/transfers", json=payload, headers={"Idempotency-Key": "busy"}).status_code
        == 201
    )
