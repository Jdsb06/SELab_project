from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def ledger_http(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Iterator[tuple[TestClient, Path]]:
    database = tmp_path / "ledger.sqlite"
    monkeypatch.setenv("LEDGER_DATABASE", str(database))
    with TestClient(app) as client:
        yield client, database
