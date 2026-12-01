from pathlib import Path

import pytest

from scripts.run_stress import main, percentile


def test_bounded_mixed_process_stress(tmp_path: Path) -> None:
    report = tmp_path / "stress.md"
    assert main(["--workers", "3", "--rounds", "4", "--output", str(report)]) == 0
    result = report.read_text()
    assert "| 1 | 96 | 40 |" in result
    assert "| 0 | PASS |" in result


def test_percentile_nearest_rank() -> None:
    assert percentile([], 0.99) == 0
    assert percentile([0.001, 0.002, 0.003], 0.5) == 2
    assert percentile([0.001, 0.002, 0.003], 0.95) == 3


def test_nonpositive_workload_is_invalid() -> None:
    with pytest.raises(SystemExit) as error:
        main(["--workers", "0"])
    assert error.value.code == 2
