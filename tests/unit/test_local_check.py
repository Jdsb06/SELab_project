import io
import subprocess
import time
import urllib.error
import urllib.request
from unittest.mock import MagicMock, patch

import pytest

from scripts import local_check


def test_command_failure_and_timeout() -> None:
    for error in (
        OSError(),
        subprocess.CalledProcessError(1, "test"),
        subprocess.TimeoutExpired("test", 1),
    ):
        with patch.object(subprocess, "run", side_effect=error):
            assert not local_check.command_step("test", ["test"])


@pytest.mark.parametrize("steps", [[False], [True, False]])
def test_prerequisite_failure(steps: list[bool]) -> None:
    with (
        patch.object(local_check, "command_step", side_effect=steps),
        patch.object(subprocess, "Popen") as start,
    ):
        assert local_check.run() == 1
        start.assert_not_called()


@pytest.mark.parametrize("mode", ["ok", "exited", "bad-fetch", "timeout", "kill"])
def test_server_cleanup(mode: str) -> None:
    process = MagicMock()
    process.poll.return_value = 1 if mode == "exited" else None
    if mode == "kill":
        process.wait.side_effect = [subprocess.TimeoutExpired("server", 3), 0]
    health = MagicMock()
    health.__enter__.side_effect = lambda: io.StringIO('{"status":"ok"}')
    report = MagicMock()
    report.status = 200
    report.read.return_value = (
        '{"status":"ok","mismatches":[],"account_count":0,"transaction_count":0}'
        if mode != "bad-fetch"
        else "{}"
    )
    fetch = MagicMock()
    fetch.__enter__.return_value = report
    effects = [health, fetch] if mode != "timeout" else urllib.error.URLError("timeout")
    with (
        patch.object(local_check, "command_step", return_value=True),
        patch.object(subprocess, "Popen", return_value=process),
        patch.object(urllib.request, "urlopen", side_effect=effects),
        patch.object(time, "monotonic", side_effect=[0, 11]),
    ):
        assert local_check.run() == (0 if mode in ("ok", "kill") else 1)
    process.terminate.assert_called_once()
    if mode == "kill":
        process.kill.assert_called_once()


@pytest.mark.parametrize("mode", ["ok", "nonempty", "dashboard", "dashboard-fail", "bundle-fail"])
def test_dashboard_smoke_and_empty_ledger_invariant(mode: str) -> None:
    report = MagicMock()
    report.status = 200
    count = int(mode == "nonempty")
    report.read.return_value = (
        f'{{"status":"ok","mismatches":[],"account_count":{count},"transaction_count":0}}'
    )
    dashboard = MagicMock()
    dashboard.status = 200
    dashboard.headers = {"Content-Security-Policy": "script-src 'self'"}
    dashboard.read.return_value = b'<div id="root"></div>' if mode == "dashboard" else b""
    fetch = MagicMock()
    fetch.__enter__.return_value = report
    serve = MagicMock()
    serve.__enter__.return_value = dashboard
    with (
        patch.object(local_check, "command_step", side_effect=[True, True, mode != "bundle-fail"]),
        patch.object(local_check, "free_port", return_value=8150),
        patch.object(local_check, "wait_for_health"),
        patch.object(subprocess, "Popen") as server,
        patch.object(urllib.request, "urlopen", side_effect=[fetch, serve]),
    ):
        assert local_check.run(dashboard=mode != "ok") == (0 if mode in {"ok", "dashboard"} else 1)
    if mode == "bundle-fail":
        server.assert_not_called()
    else:
        server.return_value.terminate.assert_called_once()


def test_wait_for_health_handles_pending_and_malformed_responses() -> None:
    ready = MagicMock()
    ready.__enter__.return_value = io.StringIO('{"status":"starting"}')
    process = MagicMock()
    process.poll.return_value = None
    with (
        patch.object(urllib.request, "urlopen", side_effect=[TimeoutError(), ready]),
        patch.object(time, "sleep") as sleep,
        pytest.raises(RuntimeError, match="unexpected health response"),
    ):
        local_check.wait_for_health(process, 8150)
    sleep.assert_called_once_with(0.1)
