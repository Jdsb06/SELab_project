"""Measure deterministic thread and process workloads against disposable WAL files."""

import argparse
import multiprocessing as mp
import platform
import sqlite3
import subprocess
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from dataclasses import dataclass
from datetime import date
from multiprocessing.queues import Queue
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier
from time import monotonic
from typing import Protocol

from app.application.ledger import LedgerError, LedgerService, Transfer
from app.providers.interfaces import DatabaseBusy
from app.providers.sqlite import SQLiteProvider

MODES = ("threads", "processes")
WORKLOADS = ("competing-debits", "concurrent-credits", "mixed", "same-key")
WORKERS, START_TIMEOUT, RESULT_TIMEOUT, BATCH_TIMEOUT = 8, 5, 15, 45


class StartBarrier(Protocol):
    def wait(self, timeout: float | None = None) -> int: ...


@dataclass(frozen=True)
class Call:
    request: Transfer
    key: str


@dataclass(frozen=True)
class Scenario:
    calls: list[Call]
    balances: dict[str, int]
    effects: int
    insufficient: int = 0


@dataclass(frozen=True)
class Result:
    case: str
    mode: str
    seconds: float
    outcomes: Counter[str]
    effects: int
    expected_balances: tuple[int, ...]
    actual_balances: tuple[int, ...]
    debit_minor: int
    credit_minor: int
    negative_wallets: int
    ok: bool


def _setup(ledger: LedgerService, case: str) -> Scenario:
    def wallet(funding: int = 0) -> str:
        account = ledger.create_wallet("INR")
        if funding:
            ledger.seed(account.id, funding)
        return account.id

    if case == "concurrent-credits":
        target = wallet()
        sources = [wallet(100) for _ in range(WORKERS)]
        calls = [Call(Transfer(source, target, "INR", 100), source) for source in sources]
        return Scenario(calls, {target: 800, **dict.fromkeys(sources, 0)}, 8)
    source = wallet(1000)
    if case == "mixed":
        target = wallet(1000)
        calls = [
            Call(Transfer(source, target, "INR", 100), str(i))
            if i % 2 == 0
            else Call(Transfer(target, source, "INR", 50), str(i))
            for i in range(WORKERS)
        ]
        return Scenario(calls, {source: 800, target: 1200}, 8)
    target = wallet()
    if case == "same-key":
        call = Call(Transfer(source, target, "INR", 250), "same")
        return Scenario([call] * WORKERS, {source: 750, target: 250}, 1)
    calls = [Call(Transfer(source, target, "INR", 200), str(i)) for i in range(WORKERS)]
    return Scenario(calls, {source: 0, target: 1000}, 5, insufficient=3)


def _transfer(database: str, call: Call, barrier: StartBarrier) -> tuple[str, str]:
    ledger = LedgerService(SQLiteProvider(database))
    barrier.wait(timeout=START_TIMEOUT)
    try:
        response = ledger.transfer(call.request, call.key)
    except LedgerError as error:
        return error.code, ""
    except DatabaseBusy:
        return "database_busy", ""
    return str(response.status_code), response.body


def _child(
    database: str, call: Call, barrier: StartBarrier, replies: Queue[tuple[str, str]]
) -> None:
    replies.put(_transfer(database, call, barrier))


def _race(database: str, calls: list[Call], mode: str) -> list[tuple[str, str]]:
    deadline = monotonic() + BATCH_TIMEOUT
    if mode == "threads":
        barrier = Barrier(len(calls))
        with ThreadPoolExecutor(max_workers=len(calls)) as pool:
            futures = [pool.submit(_transfer, database, call, barrier) for call in calls]
            return [
                future.result(timeout=max(0, min(RESULT_TIMEOUT, deadline - monotonic())))
                for future in futures
            ]
    ctx = mp.get_context("spawn")
    start = ctx.Barrier(len(calls))
    replies: Queue[tuple[str, str]] = ctx.Queue()
    workers = [ctx.Process(target=_child, args=(database, call, start, replies)) for call in calls]
    started = []
    try:
        for worker in workers:
            worker.start()
            started.append(worker)
        return [
            replies.get(timeout=max(0, min(RESULT_TIMEOUT, deadline - monotonic()))) for _ in calls
        ]
    finally:
        for worker in started:
            worker.join(timeout=1)
            if worker.is_alive():
                worker.kill()
                worker.join(timeout=1)
        replies.close()
        replies.join_thread()


def exercise(database: Path, mode: str, case: str) -> Result:
    provider = SQLiteProvider(str(database))
    provider.initialize()
    scenario = _setup(LedgerService(provider), case)
    start = monotonic()
    replies = _race(str(database), scenario.calls, mode)
    seconds = monotonic() - start
    outcomes = Counter(code for code, _ in replies)
    expected_outcomes = Counter({"201": WORKERS - scenario.insufficient})
    if scenario.insufficient:
        expected_outcomes["insufficient_funds"] = scenario.insufficient
    with closing(provider.connect()) as connection:
        wallet_rows = connection.execute(
            "SELECT id,balance FROM accounts WHERE kind='USER_WALLET'"
        ).fetchall()
        expected = tuple(scenario.balances.values())
        stored = dict(wallet_rows)
        actual = tuple(stored[id] for id in scenario.balances)
        counts, debits, credits = connection.execute(
            "SELECT COUNT(DISTINCT t.id),"
            "SUM(CASE WHEN direction='DEBIT' THEN amount_minor ELSE 0 END),"
            "SUM(CASE WHEN direction='CREDIT' THEN amount_minor ELSE 0 END) "
            "FROM transactions t JOIN entries e ON e.txn_id=t.id WHERE t.type='TRANSFER'"
        ).fetchone()
        postings, events, keys = connection.execute(
            "SELECT (SELECT COUNT(*) FROM entries e JOIN transactions t ON e.txn_id=t.id "
            "WHERE t.type='TRANSFER'), (SELECT COUNT(*) FROM events WHERE type='TRANSFER'), "
            "(SELECT COUNT(*) FROM idempotency_keys WHERE status='COMPLETED')"
        ).fetchone()
    negative = sum(balance < 0 for balance in stored.values())
    unique_results = len({body for code, body in replies if code == "201"})
    ok = (
        outcomes == expected_outcomes
        and stored == scenario.balances
        and not negative
        and counts == events == keys == unique_results == scenario.effects
        and postings == 2 * counts
        and debits == credits
    )
    return Result(
        case, mode, seconds, outcomes, counts, expected, actual, debits, credits, negative, ok
    )


def _report(results: list[Result], day: date, commit: str) -> str:
    header = [
        f"# WAL concurrency verification — {day}",
        "",
        f"Runtime: Python {platform.python_version()}, SQLite {sqlite3.sqlite_version}, "
        f"{platform.system()} {platform.release()} ({platform.machine()}). Code commit: `{commit}`.",
        "",
        "Command: `python -m scripts.run_concurrency`. Each row uses a new temporary "
        "file-backed SQLite database in WAL mode, with eight deterministic workers and one connection "
        "per request. The writer timeout is 5000 ms total, the start barrier is 5 s, the result timeout "
        "is 15 s, and the batch deadline is 45 s. Client retries: 0. The same-key workload "
        "submits eight calls with identical keys and payloads. Amounts and totals are in INR minor units.",
        "",
        "| Workload | Mode | Seconds | Result counts | Transfers | Expected balances | Actual balances | Debits / credits | Negative wallets | Result |",
        "| --- | --- | ---: | --- | ---: | --- | --- | --- | ---: | --- |",
    ]
    for result in results:
        counts = ", ".join(f"{key}={value}" for key, value in sorted(result.outcomes.items()))
        header.append(
            f"| {result.case} | {result.mode} | {result.seconds:.3f} | {counts} | {result.effects} | "
            f"{result.expected_balances} | {result.actual_balances} | "
            f"{result.debit_minor} / {result.credit_minor} | {result.negative_wallets} | "
            f"{'PASS' if result.ok else 'FAIL'} |"
        )
    return "\n".join(header) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--date", type=date.fromisoformat, default=date.today())
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    path = args.output or Path("docs/testing/results") / f"concurrency-{args.date}.md"
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    with TemporaryDirectory(prefix="ledger-concurrency-") as directory:
        results = [
            exercise(Path(directory) / f"{mode}-{case}.sqlite", mode, case)
            for mode in MODES
            for case in WORKLOADS
        ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(_report(results, args.date, revision), encoding="utf-8")
    print(path)
    return int(not all(result.ok for result in results))


if __name__ == "__main__":
    raise SystemExit(main())
