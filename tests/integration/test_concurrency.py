import multiprocessing as mp
from pathlib import Path

import pytest

from app.application.ledger import LedgerService
from app.providers.sqlite import SQLiteProvider
from scripts.run_concurrency import MODES, WORKLOADS, exercise


@pytest.mark.parametrize("mode", MODES)
@pytest.mark.parametrize("case", WORKLOADS)
def test_core_workloads(tmp_path: Path, mode: str, case: str) -> None:
    result = exercise(tmp_path / f"{case}.sqlite", mode, case)
    assert result.ok, result


def _seed_worker(database: str, wallet: str, start: object, output: object) -> None:
    # Import CLI inside each child to run it with that process's own configuration.
    import os
    from multiprocessing.queues import Queue
    from threading import Barrier
    from typing import cast

    from app.cli import main

    os.environ.update(LEDGER_DATABASE=database, LEDGER_ENV="demo", ALLOW_SEEDING="true")
    cast(Barrier, start).wait(timeout=5)
    cast("Queue[int]", output).put(main(["seed", "--wallet", wallet, "--amount", "100"]))


def test_two_seed_processes_have_one_effect(tmp_path: Path) -> None:
    database = str(tmp_path / "seed.sqlite")
    provider = SQLiteProvider(database)
    provider.initialize()
    ledger = LedgerService(provider)
    wallet = ledger.create_wallet("INR")
    ctx = mp.get_context("spawn")
    start = ctx.Barrier(2)
    output = ctx.Queue()
    children = [
        ctx.Process(target=_seed_worker, args=(database, wallet.id, start, output))
        for _ in range(2)
    ]
    for child in children:
        child.start()
    try:
        assert sorted(output.get(timeout=15) for _ in children) == [0, 1]
    finally:
        for child in children:
            child.join(timeout=2)
            if child.is_alive():
                child.kill()
                child.join(timeout=2)
        output.close()
        output.join_thread()
    assert [child.exitcode for child in children] == [0, 0]
    assert ledger.wallet(wallet.id).balance == 100


def test_report_cli_records_observed_workload(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from scripts import run_concurrency

    output = tmp_path / "results" / "report.md"
    monkeypatch.setattr(run_concurrency, "MODES", ("threads",))
    monkeypatch.setattr(run_concurrency, "WORKLOADS", ("same-key",))
    assert run_concurrency.main(["--date", "2026-11-24", "--output", str(output)]) == 0
    text = output.read_text()
    assert "2026-11-24" in text and "WAL mode" in text
    assert "| 201=8 | 1 | (750, 250) | (750, 250) | 250 / 250 | 0 | PASS |" in text
