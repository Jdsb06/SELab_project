from collections.abc import Callable
from pathlib import Path
from time import perf_counter
from typing import cast

import pytest
from fastapi.testclient import TestClient

from app.application.ledger import LedgerService
from app.providers.sqlite import SQLiteProvider
from scripts.run_stress import percentile


@pytest.mark.performance
def test_endpoint_p95_budgets(
    ledger_http: tuple[TestClient, Path], monkeypatch: pytest.MonkeyPatch
) -> None:
    client, database = ledger_http
    monkeypatch.setenv("LEDGER_ADMIN_KEY", "benchmark-fixture")
    ledger = LedgerService(SQLiteProvider(str(database)))
    source, target = [ledger.create_wallet("INR").id for _ in range(2)]
    ledger.seed(source, 80)
    payload = {
        "source_account_id": source,
        "destination_account_id": target,
        "currency": "INR",
        "amount_minor": 1,
    }

    def transfer(index: int) -> int:
        return cast(
            int,
            client.post(
                "/v1/transfers", headers={"Idempotency-Key": f"budget-{index}"}, json=payload
            ).status_code,
        )

    def budget(name: str, call: Callable[[int], int], expected: int, maximum: int) -> None:
        times = []
        for index in range(40):
            start = perf_counter()
            result = call(index)
            elapsed = perf_counter() - start
            assert result == expected
            if index >= 5:
                times.append(elapsed)
        p95 = percentile(sorted(times), 0.95)
        print(f"{name} p95 {p95:.3f} ms over {len(times)} calls (budget {maximum} ms)")
        assert p95 <= maximum

    budget("health", lambda _: client.get("/health").status_code, 200, 60)
    budget("wallet", lambda _: client.get(f"/v1/wallets/{source}").status_code, 200, 100)
    budget("transfer", transfer, 201, 125)
    budget(
        "reconciliation",
        lambda _: (
            client.get(
                "/v1/admin/reconciliation", headers={"X-Admin-Key": "benchmark-fixture"}
            ).status_code
        ),
        200,
        150,
    )


def test_dashboard_startup_requires_a_boolean_flag(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from app.main import app

    monkeypatch.setenv("LEDGER_DATABASE", str(tmp_path / "flag.sqlite"))
    monkeypatch.setenv("EXT_DASHBOARD", "enabled")
    with pytest.raises(ValueError, match="must be true or false"), TestClient(app):
        pytest.fail("Invalid configuration started")
