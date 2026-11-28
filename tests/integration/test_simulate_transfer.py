from typing import Any

import pytest

from scripts import simulate_transfer


def test_skill_reports_conserved_balances(capsys: pytest.CaptureFixture[str]) -> None:
    assert simulate_transfer.main([]) == 0
    output = capsys.readouterr().out
    for step in ("wallets", "seed", "transfer", "replay", "concurrent", "reconciliation"):
        assert f"PASS {step}" in output
    assert "sender=550 recipient=450 total=1000" in output
    assert "PASS simulate-transfer" in output


def test_skill_fails_on_reconciliation_disagreement(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    real_request = simulate_transfer.request

    def discrepant(
        server: str,
        path: str,
        *,
        body: dict[str, object] | None = None,
        headers: dict[str, str] | None = None,
        status: int = 200,
    ) -> tuple[bytes, dict[str, Any]]:
        raw, payload = real_request(server, path, body=body, headers=headers, status=status)
        if path == "/v1/admin/reconciliation":
            payload["status"] = "mismatch"
        return raw, payload

    monkeypatch.setattr(simulate_transfer, "request", discrepant)
    assert simulate_transfer.main([]) == 1
    output = capsys.readouterr().out
    assert "FAIL simulate-transfer: reconciliation did not pass" in output
    assert "PASS reconciliation" not in output


def test_simulated_merchant_skill_reconciles(capsys: pytest.CaptureFixture[str]) -> None:
    assert simulate_transfer.main(["--stripe-simulated"]) == 0
    output = capsys.readouterr().out
    assert "PASS merchant capture: authorization and exact replay" in output
    assert "debits=credits=1825 minor units" in output
