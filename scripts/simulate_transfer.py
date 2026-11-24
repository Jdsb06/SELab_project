"""SK-1: verify real transfers against a disposable loopback ledger."""

import argparse
import json
import os
import secrets
import subprocess
import sys
import urllib.request
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier
from typing import Any, cast

from scripts.local_check import ROOT, free_port, stop_server, wait_for_health

TIMEOUT = 8
OPENING = 1_000
FIRST = 200
PARALLEL = (150, 100)


@contextmanager
def demo_server() -> Iterator[tuple[str, dict[str, str]]]:
    port = free_port()
    with TemporaryDirectory(prefix="simulate-transfer-") as directory:
        env = {
            **os.environ,
            "LEDGER_DATABASE": str(Path(directory) / "demo.sqlite"),
            "LEDGER_ADMIN_KEY": secrets.token_urlsafe(32),
            "LEDGER_ENV": "demo",
            "ALLOW_SEEDING": "true",
        }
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
        try:
            wait_for_health(process, port)
            yield f"http://127.0.0.1:{port}", env
        finally:
            stop_server(process)


def request(
    server: str,
    path: str,
    *,
    body: dict[str, object] | None = None,
    headers: dict[str, str] | None = None,
    status: int = 200,
) -> tuple[bytes, dict[str, Any]]:
    data = json.dumps(body).encode() if body is not None else None
    effective_headers = {"Content-Type": "application/json", **(headers or {})}
    call = urllib.request.Request(f"{server}{path}", data=data, headers=effective_headers)
    with urllib.request.urlopen(call, timeout=TIMEOUT) as response:
        require(response.status == status, f"expected HTTP {status} for {path}")
        raw = response.read()
    obj = json.loads(raw)
    require(isinstance(obj, dict), f"invalid JSON response for {path}")
    return raw, cast(dict[str, Any], obj)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def simulate(server: str, env: dict[str, str]) -> None:
    _, a = request(server, "/v1/wallets", body={"currency": "INR"}, status=201)
    _, b = request(server, "/v1/wallets", body={"currency": "INR"}, status=201)
    require(a["balance"] == b["balance"] == 0 and a["id"] != b["id"], "invalid fresh wallets")
    source, target = str(a["id"]), str(b["id"])
    print("PASS wallets: two distinct INR wallets at zero")

    seed = subprocess.run(
        [sys.executable, "-m", "app.cli", "seed", "--wallet", source, "--amount", str(OPENING)],
        cwd=ROOT,
        env=env,
        text=True,
        capture_output=True,
        check=True,
        timeout=TIMEOUT,
    )
    require(json.loads(seed.stdout)["type"] == "SEED", "seed did not create a SEED transaction")
    print(f"PASS seed: sender={OPENING} recipient=0")

    def balances() -> tuple[int, int]:
        _, left = request(server, f"/v1/wallets/{source}")
        _, right = request(server, f"/v1/wallets/{target}")
        return cast(int, left["balance"]), cast(int, right["balance"])

    def transfer(amount: int, key: str) -> tuple[bytes, dict[str, Any]]:
        return request(
            server,
            "/v1/transfers",
            body={
                "source_account_id": source,
                "destination_account_id": target,
                "currency": "INR",
                "amount_minor": amount,
            },
            headers={"Idempotency-Key": key},
            status=201,
        )

    require(balances() == (OPENING, 0), "opening balances did not match")
    original, first_txn = transfer(FIRST, "simulate-first")
    require(balances() == (OPENING - FIRST, FIRST), "first transfer balances did not match")
    print(f"PASS transfer: sender={OPENING - FIRST} recipient={FIRST}")
    replay, _ = transfer(FIRST, "simulate-first")
    require(
        replay == original and balances() == (OPENING - FIRST, FIRST), "replay changed the result"
    )
    print("PASS replay: identical response and one financial effect")

    barrier = Barrier(len(PARALLEL))

    def concurrent(amount: int) -> str:
        barrier.wait(timeout=5)
        _, txn = transfer(amount, f"simulate-parallel-{amount}")
        return str(txn["id"])

    with ThreadPoolExecutor(max_workers=len(PARALLEL)) as pool:
        jobs = [pool.submit(concurrent, amount) for amount in PARALLEL]
        ids = {job.result(timeout=TIMEOUT + 2) for job in jobs}
    credited = FIRST + sum(PARALLEL)
    expected = (OPENING - credited, credited)
    require(
        len(ids | {first_txn["id"]}) == 3 and balances() == expected,
        "concurrent transfers or expected balances did not match",
    )
    print(f"PASS concurrent: sender={expected[0]} recipient={expected[1]} total={sum(expected)}")

    _, report = request(
        server,
        "/v1/admin/reconciliation",
        headers={"X-Admin-Key": env["LEDGER_ADMIN_KEY"]},
    )
    require(report["status"] == "ok" and not report["mismatches"], "reconciliation did not pass")
    total = {"INR": OPENING + credited}
    require(
        report["account_count"] == 3
        and report["transaction_count"] == 4
        and report["debit_totals"] == report["credit_totals"] == total,
        "reconciliation counts or totals did not match",
    )
    comparisons = {
        row["wallet_id"]: (row["stored_balance"], row["ledger_balance"], row["matches"])
        for row in report["wallet_comparisons"]
    }
    require(
        comparisons
        == {source: (expected[0], expected[0], True), target: (expected[1], expected[1], True)},
        "reconciliation wallet snapshots did not match",
    )
    print(f"PASS reconciliation: four transactions, debits=credits={total['INR']} minor units")


def main(argv: list[str] | None = None) -> int:
    argparse.ArgumentParser(description=__doc__).parse_args(argv)
    try:
        with demo_server() as (server, env):
            simulate(server, env)
    except RuntimeError as error:
        print(f"FAIL simulate-transfer: {error}")
        return 1
    except (OSError, subprocess.SubprocessError, KeyError, TypeError, ValueError) as error:
        print(f"FAIL simulate-transfer: {type(error).__name__}")
        return 1
    print("PASS simulate-transfer")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
