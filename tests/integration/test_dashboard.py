from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app


def test_dashboard_disable_and_csp(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LEDGER_DATABASE", str(tmp_path / "dashboard.sqlite"))
    monkeypatch.setenv("EXT_DASHBOARD", "false")
    with TestClient(app) as client:
        assert client.get("/app").status_code == 404
        assert client.get("/app/assets/main.js").status_code == 404
        assert client.post("/v1/wallets", json={"currency": "INR"}).status_code == 201
    assets = tmp_path / "assets"
    assets.mkdir()
    (assets / "index.html").write_text("<!doctype html><title>Dashboard</title>")
    monkeypatch.setenv("EXT_DASHBOARD", "true")
    monkeypatch.setenv("LEDGER_DASHBOARD_DIR", str(assets))
    with TestClient(app) as client:
        response = client.get("/app")
        assert response.status_code == 200
        assert "script-src 'self'" in response.headers["Content-Security-Policy"]
        assert "unsafe-inline" not in response.headers["Content-Security-Policy"]
        assert response.headers["X-Content-Type-Options"] == "nosniff"
        assert client.get("/app/missing.js").status_code == 404
        assert client.get("/health").json() == {"status": "ok"}
