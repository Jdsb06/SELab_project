"""SK-2 v1: bounded build/test/server/read-only smoke check with cleanup."""

import argparse
import json
import os
import secrets
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def command_step(name: str, command: list[str]) -> bool:
    try:
        subprocess.run(command, cwd=ROOT, check=True, timeout=120)
    except (OSError, subprocess.SubprocessError) as exc:
        print(f"FAIL {name}: {exc}", flush=True)
        return False
    print(f"PASS {name}", flush=True)
    return True


def run() -> int:
    if not command_step("build", [sys.executable, "-m", "build", "--wheel"]):
        for step in ("tests", "server", "fetch"):
            print(f"FAIL {step}: build prerequisite failed")
        return 1
    if not command_step("tests", [sys.executable, "-m", "pytest", "-q"]):
        for step in ("server", "fetch"):
            print(f"FAIL {step}: tests prerequisite failed")
        return 1
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    # This key is generated here, never printed or passed on the command line.
    key = secrets.token_urlsafe(32)
    with tempfile.TemporaryDirectory(prefix="ledger-check-") as directory:
        env = {
            **os.environ,
            "LEDGER_ADMIN_KEY": key,
            "LEDGER_DATABASE": str(Path(directory) / "check.sqlite"),
        }
        process = None
        server_ready = False
        try:
            process = subprocess.Popen(
                [
                    sys.executable,
                    "-m",
                    "uvicorn",
                    "app.main:app",
                    "--host",
                    "127.0.0.1",
                    "--port",
                    str(port),
                ],
                cwd=ROOT,
                env=env,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            deadline = time.monotonic() + 10
            while True:
                if process.poll() is not None:
                    raise RuntimeError("server exited before readiness")
                try:
                    with urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=1) as r:
                        if json.load(r) != {"status": "ok"}:
                            raise RuntimeError("unexpected health response")
                    break
                except (urllib.error.URLError, TimeoutError):
                    if time.monotonic() >= deadline:
                        raise RuntimeError("readiness timeout") from None
                    time.sleep(0.1)
            server_ready = True
            print("PASS server", flush=True)
            request = urllib.request.Request(
                f"http://127.0.0.1:{port}/admin/reconciliation", headers={"X-Admin-Key": key}
            )
            with urllib.request.urlopen(request, timeout=3) as response:
                body = json.load(response)
                if response.status != 200 or body.get("status") != "ok" or body.get("mismatches"):
                    raise RuntimeError("reconciliation failed")
                if body.get("account_count") != 0 or body.get("transaction_count") != 0:
                    raise RuntimeError("expected disposable empty state")
            print("PASS fetch (empty ledger reconciliation)", flush=True)
            return 0
        except (OSError, RuntimeError, ValueError) as exc:
            if not server_ready:
                print(f"FAIL server: {type(exc).__name__}", flush=True)
            print(f"FAIL fetch: {type(exc).__name__}", flush=True)
            return 1
        finally:
            if process is not None:
                process.terminate()
                try:
                    process.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=3)


def main() -> int:
    argparse.ArgumentParser(description=__doc__).parse_args()
    return run()


if __name__ == "__main__":
    raise SystemExit(main())
