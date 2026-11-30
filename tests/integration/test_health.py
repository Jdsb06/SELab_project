from pathlib import Path

from fastapi.testclient import TestClient


def test_health_returns_service_status(ledger_http: tuple[TestClient, Path]) -> None:
    client, _ = ledger_http
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_health_is_read_only(ledger_http: tuple[TestClient, Path]) -> None:
    client, _ = ledger_http
    response = client.post("/health")
    assert response.status_code == 405
