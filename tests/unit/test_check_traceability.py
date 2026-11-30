import runpy
import subprocess
import sys
from pathlib import Path

import pytest

from tools.check_traceability import audit, main, requirements

HEADER = "| Requirement | PR | Test |\n| --- | --- | --- |\n"


def test_audit_checks_test_column_and_existing_paths(tmp_path: Path) -> None:
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests/test_ledger.py").touch()
    matrix = (
        HEADER
        + "| FR-1 Ledger | pending | [test](../tests/test_ledger.py) |\n"
        + "| FR-2 Ledger | [test](../tests/test_ledger.py) | planned |\n"
        + "| FR-3 Ledger | pending | [test](../tests/test_missing.py) |\n"
        + "| FR-4 Ledger | pending | [test](https://example.org/tests/test_ledger.py) |\n"
        + "| FR-5 Ledger | pending | [test](../tests/test_ledger.py) |\n"
    )
    assert audit(tmp_path, {"FR-1"}, HEADER + matrix.splitlines()[2]) == []
    failures = audit(tmp_path, {"FR-1", "FR-2", "FR-3", "FR-4", "NFR-1"}, matrix)
    assert [failure.split(":")[0] for failure in failures] == [
        "FR-2",
        "FR-3",
        "FR-4",
        "NFR-1",
        "FR-5",
    ]
    assert audit(tmp_path, {"FR-1"}, HEADER + (matrix.splitlines()[2] + "\n") * 2) == [
        "FR-1: duplicate traceability rows"
    ]


def test_requirement_sources_exclude_appendix_and_amendment_cross_references() -> None:
    assert requirements(
        "FR-1 NFR-1 SK-1 TQ-1\nAppendix B Analysis Models\nFR-99",
        "| EXT-1 | Acceptance |\n## EXT-2: dashboard\nSee EXT-42.",
    ) == {"FR-1", "NFR-1", "SK-1", "TQ-1", "EXT-1", "EXT-2"}


def test_cli_reports_missing_input(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "argv", ["check_traceability", "--root", str(tmp_path)])
    assert main() == 1


def test_cli_reports_candidate_with_and_without_tests(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    docs = tmp_path / "docs"
    (docs / "srs").mkdir(parents=True)
    (docs / "srs/SRS-1.2-amendment.md").write_text("## EXT-9 Dashboard")
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests/test_ledger.py").touch()
    text = "FR-1 NFR-1 SK-1 TQ-1\nAppendix B Analysis Models"
    monkeypatch.setattr(sys, "argv", ["check_traceability", "--root", str(tmp_path)])
    monkeypatch.setattr(subprocess, "run", lambda *a, **kw: subprocess.CompletedProcess(a, 0, text))
    path = docs / "traceability.md"
    path.write_text(HEADER + "| FR-1 | PR | planned |\n")
    assert main() == 1
    matrix = HEADER + "".join(
        f"| {key} | PR | [test](../tests/test_ledger.py) |\n"
        for key in ("FR-1", "NFR-1", "SK-1", "TQ-1", "EXT-9")
    )
    path.write_text(matrix + "\nText after table.\n| FR-77 | PR | ignored |\n")
    with pytest.raises(SystemExit) as result:
        runpy.run_path(
            str(Path(__file__).parents[2] / "tools/check_traceability.py"), run_name="__main__"
        )
    assert result.value.code == 0


@pytest.mark.parametrize(
    "pdf,amendment,reason",
    [
        ("FR-1", "## EXT-1 Test", "heading"),
        ("FR-1\nAppendix B Analysis Models", "## EXT-1 Test", "families"),
        ("FR-1 NFR-1 SK-1 TQ-1\nAppendix B Analysis Models", "See EXT-1", "extension"),
    ],
)
def test_invalid_requirement_sources_fail(pdf: str, amendment: str, reason: str) -> None:
    with pytest.raises(ValueError, match=reason):
        requirements(pdf, amendment)
