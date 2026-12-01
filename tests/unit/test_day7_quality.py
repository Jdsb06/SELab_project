import json
from pathlib import Path

import pytest

from tools.check_quality import main


@pytest.mark.parametrize(
    "overall,domain,expected", [(92, 95, 0), (91, 100, 1), (100, 94, 1), (0, 0, 1)]
)
def test_branch_coverage_gate(tmp_path: Path, overall: int, domain: int, expected: int) -> None:
    report = tmp_path / "coverage.json"
    report.write_text(
        json.dumps(
            {
                "totals": {"covered_branches": overall, "num_branches": 100 if overall else 0},
                "files": {
                    "app/domain/ledger.py": {
                        "summary": {"covered_branches": domain, "num_branches": 100}
                    },
                    "app/http.py": {"summary": {"covered_branches": 100, "num_branches": 100}},
                },
            }
        )
    )
    assert main(["branches", str(report)]) == expected


@pytest.mark.parametrize("killed,total,expected", [(8, 10, 0), (7, 10, 1), (0, 0, 1)])
def test_mutation_gate(tmp_path: Path, killed: int, total: int, expected: int) -> None:
    report = tmp_path / "mutants.json"
    report.write_text(json.dumps({"total": total, "killed": killed, "no_tests": total - killed}))
    assert main(["mutation", str(report)]) == expected


def test_missing_report_is_a_failure(tmp_path: Path) -> None:
    assert main(["mutation", str(tmp_path / "missing.json")]) == 1
