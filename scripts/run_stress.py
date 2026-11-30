"""Measure a mixed multi-process WAL workload using a disposable file."""

import argparse
import json
import multiprocessing as mp
import platform
import sqlite3
from collections import Counter
from contextlib import closing
from dataclasses import dataclass
from datetime import date
from math import ceil
from multiprocessing.connection import Connection
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic, perf_counter

from app.application.ledger import LedgerService, Transfer
from app.application.reconciliation import reconcile
from app.extensions.merchants import MerchantService
from app.extensions.payments import PaymentService
from app.providers.sqlite import SQLiteProvider

WRITER_TIMEOUT_MS = 5_000
WORKER_TIMEOUT = 45


@dataclass(frozen=True)
class Workload:
    database: str
    source: str
    target: str
    owner: str
    merchant: str
    rounds: int


def worker(workload: Workload, slot: int, pipe: Connection) -> None:
    provider = SQLiteProvider(workload.database, busy_timeout_ms=WRITER_TIMEOUT_MS)
    ledger = LedgerService(provider)
    payments = PaymentService(provider)
    timings: list[float] = []
    try:
        for index in range(workload.rounds):
            shared, local = f"shared-{index}", f"worker-{slot}-{index}"
            request = Transfer(workload.source, workload.target, "INR", 1)
            start = perf_counter()
            ledger.transfer(request, shared)
            timings.append(perf_counter() - start)
            start = perf_counter()
            txn = ledger.transfer(request, local)
            timings.append(perf_counter() - start)
            start = perf_counter()
            assert ledger.transfer(request, local) == txn
            timings.append(perf_counter() - start)
            start = perf_counter()
            ledger.reverse(json.loads(txn.body)["id"], local)
            timings.append(perf_counter() - start)
            start = perf_counter()
            intent = payments.create(workload.owner, workload.merchant, "INR", 2, local)
            timings.append(perf_counter() - start)
            intent_id = json.loads(intent.body)["id"]
            start = perf_counter()
            payments.confirm(workload.owner, intent_id, workload.source, local)
            timings.append(perf_counter() - start)
            start = perf_counter()
            captured = payments.capture(workload.owner, intent_id, local)
            timings.append(perf_counter() - start)
            start = perf_counter()
            assert payments.capture(workload.owner, intent_id, local) == captured
            timings.append(perf_counter() - start)
        pipe.send(timings)
    finally:
        pipe.close()


def parallel(workload: Workload, workers: int) -> tuple[list[float], int]:
    context = mp.get_context("spawn")
    children = []
    timings = []
    timeouts = 0
    deadline = monotonic() + WORKER_TIMEOUT
    try:
        for slot in range(workers):
            receiver, sender = context.Pipe(duplex=False)
            child = context.Process(target=worker, args=(workload, slot, sender))
            child.start()
            sender.close()
            children.append((receiver, child))
        for receiver, _ in children:
            if not receiver.poll(max(0, deadline - monotonic())):
                timeouts += 1
                continue
            try:
                timings.extend(receiver.recv())
            except EOFError as error:
                raise RuntimeError("Stress worker exited without publishing timings") from error
    finally:
        for receiver, child in children:
            receiver.close()
            child.join(1)
            if child.is_alive():
                child.kill()
                child.join(1)
    return timings, timeouts


@dataclass(frozen=True)
class Result:
    seconds: float
    requests: int
    throughput: float
    effects: int
    timeouts: int
    p50: float
    p95: float
    p99: float
    ok: bool


def measure(database: Path, workers: int, rounds: int) -> Result:
    provider = SQLiteProvider(str(database))
    provider.initialize()
    ledger = LedgerService(provider)
    source, target = [ledger.create_wallet("INR").id for _ in range(2)]
    merchant = MerchantService(provider).provision("Stress merchant", "INR", "mk_" + "t" * 40)
    owner, merchant_account = merchant["merchant_id"], merchant["account_id"]
    initial = 10 * workers * rounds
    ledger.seed(source, initial)
    workload = Workload(str(database), source, target, owner, merchant_account, rounds)
    start = perf_counter()
    timings, timeouts = parallel(workload, workers)
    seconds = perf_counter() - start

    with closing(provider.connect(read_only=True)) as connection:
        actual = Counter(
            dict(connection.execute("SELECT type, COUNT(*) FROM transactions GROUP BY type"))
        )
        integrity = connection.execute("PRAGMA integrity_check").fetchall()
        foreign_keys = connection.execute("PRAGMA foreign_key_check").fetchall()
        merchant_balance = connection.execute(
            "SELECT balance FROM accounts WHERE id=?", (merchant_account,)
        ).fetchone()[0]
    effects = workers * rounds
    expected = Counter(SEED=1, TRANSFER=rounds + effects, REVERSAL=effects, CAPTURE=effects)
    report = reconcile(provider)
    ok = (
        not timeouts
        and len(timings) == 8 * effects
        and actual == expected
        and ledger.wallet(source).balance == initial - rounds - 2 * effects
        and ledger.wallet(target).balance == rounds
        and merchant_balance == 2 * effects
        and report.status == "ok"
        and integrity == [("ok",)]
        and not foreign_keys
    )
    ordered = sorted(timings)
    return Result(
        seconds,
        len(timings),
        len(timings) / seconds,
        sum(actual.values()) - 1,
        timeouts,
        percentile(ordered, 0.5),
        percentile(ordered, 0.95),
        percentile(ordered, 0.99),
        ok,
    )


def percentile(ordered: list[float], quantile: float) -> float:
    return 1000 * ordered[ceil(quantile * len(ordered)) - 1] if ordered else 0.0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--rounds", type=int, default=24)
    parser.add_argument("--repeat", type=int, default=1)
    parser.add_argument("--date", type=date.fromisoformat, default=date.today())
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    if min(args.workers, args.rounds, args.repeat) < 1:
        parser.error("workers, rounds and repeat must be positive")
    output = args.output or Path("docs/testing/results") / f"stress-{args.date}.md"
    header = f"""# Mixed WAL stress on {args.date}

Python {platform.python_version()}, SQLite {sqlite3.sqlite_version},
{platform.system()} {platform.release()} ({platform.machine()}).
{args.workers} spawned workers × {args.rounds} rounds × 8 requests per run.
Each round runs shared and unique transfers, exact replays, reversal,
payment creation, authorization, capture and capture replay on hot accounts.
The writer budget was {WRITER_TIMEOUT_MS} ms, the worker deadline was
{WORKER_TIMEOUT} s and infrastructure retries were disabled. Throughput
includes process startup. Latencies measure individual service calls.

| Run | Requests | Effects | Duration s | Requests/s | p50 ms | p95 ms | p99 ms | Timeouts | Result |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
"""
    with TemporaryDirectory(prefix="ledger-stress-") as directory:
        results = [
            measure(Path(directory) / f"run-{index}.sqlite", args.workers, args.rounds)
            for index in range(args.repeat)
        ]
    rows = [
        f"| {index} | {result.requests} | {result.effects} | {result.seconds:.3f} | "
        f"{result.throughput:.0f} | {result.p50:.3f} | {result.p95:.3f} | "
        f"{result.p99:.3f} | {result.timeouts} | {'PASS' if result.ok else 'FAIL'} |"
        for index, result in enumerate(results, 1)
    ]
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(header + "\n".join(rows) + "\n", encoding="utf-8")
    print(output)
    return int(not all(result.ok for result in results))


if __name__ == "__main__":
    raise SystemExit(main())
