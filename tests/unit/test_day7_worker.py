import runpy
import sys
from pathlib import Path
from unittest.mock import MagicMock

import pytest

from app import webhook_worker
from app.extensions.config import ExtensionConfig
from app.extensions.observability import ExtensionLimits
from app.extensions.webhooks import WebhookService


@pytest.mark.parametrize("extensions", ["payouts", "webhooks"])
def test_merchant_extension_prerequisites(extensions: str) -> None:
    with pytest.raises(ValueError, match="require merchants"):
        ExtensionConfig.parse(extensions)


@pytest.mark.parametrize("configured", ["0", "10001", "free"])
def test_invalid_request_budgets_are_rejected(configured: str) -> None:
    with pytest.raises(ValueError, match="between 1 and 10000"):
        ExtensionLimits(configured)


def test_worker_rejects_feature_off(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LEDGER_EXTENSIONS", "")
    monkeypatch.setattr(sys, "argv", ["webhook_worker"])
    with pytest.raises(SystemExit) as result:
        webhook_worker.main()
    assert result.value.code == 2


@pytest.mark.parametrize("once", [True, False])
def test_worker_once_and_clean_interrupt(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, once: bool
) -> None:
    database = tmp_path / "worker.sqlite"
    monkeypatch.setenv("LEDGER_EXTENSIONS", "merchants,webhooks")
    monkeypatch.setenv("LEDGER_DATABASE", str(database))
    monkeypatch.setattr(sys, "argv", ["webhook_worker", "--once"] if once else ["webhook_worker"])
    if once:
        with pytest.raises(SystemExit) as result:
            runpy.run_path(webhook_worker.__file__, run_name="__main__")
        assert result.value.code == 0
        assert database.exists()
    else:
        run_once = MagicMock(side_effect=[True, False, KeyboardInterrupt])
        sleep = MagicMock()
        monkeypatch.setattr(WebhookService, "run_once", run_once)
        monkeypatch.setattr(webhook_worker, "sleep", sleep)
        assert webhook_worker.main() == 0
        assert run_once.call_count == 3
        sleep.assert_called_once_with(1)
