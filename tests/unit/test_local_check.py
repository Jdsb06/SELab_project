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
