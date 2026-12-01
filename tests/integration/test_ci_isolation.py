from pathlib import Path

from fastapi.testclient import TestClient

from app.providers.sqlite import SQLiteProvider


def test_api_wallet_writes_are_isolated_to_the_fixture_file(
    ledger_http: tuple[TestClient, Path], tmp_path: Path
) -> None:
    client, database = ledger_http
    response = client.post("/v1/wallets", json={"currency": "INR"})
    assert response.status_code == 201
    wallet_id = response.json()["id"]
    assert client.get(f"/v1/wallets/{wallet_id}").status_code == 200

    separate = SQLiteProvider(str(tmp_path / "independent.sqlite"))
    separate.initialize()
    with separate.read() as session:
        assert session.account(wallet_id) is None
    with SQLiteProvider(str(database)).read() as session:
        assert session.account(wallet_id) is not None
