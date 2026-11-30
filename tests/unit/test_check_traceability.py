from pathlib import Path

from tools.check_traceability import audit, requirements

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
