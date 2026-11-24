from pathlib import Path

import pytest

from tools.brain_workflow import main
from tools.validate_skills import validate


def vault(tmp_path: Path) -> Path:
    for directory in ("inbox", "projects", "areas", "resources", "archive"):
        (tmp_path / directory).mkdir()
    for name in ("index.md", "log.md"):
        (tmp_path / name).write_text("# Human navigation\n")
    (tmp_path / "resources" / "evidence.md").write_text(
        "---\ntitle: Evidence\ntype: research\ncreated: 2026-11-23\n"
        "requirements: [FR-1]\nsources: [primary source]\n---\nLedger evidence\n"
    )
    return tmp_path


@pytest.mark.parametrize(
    "mode,arguments",
    [("ingest", ["--source", "primary"]), ("refine", []), ("query", ["--query", "ledger"])],
)
def test_valid_preflight_is_read_only(tmp_path: Path, mode: str, arguments: list[str]) -> None:
    root = vault(tmp_path)
    before = {str(p): p.read_bytes() for p in root.rglob("*") if p.is_file()}
    assert main([mode, "--root", str(root), *arguments]) == 0
    assert before == {str(p): p.read_bytes() for p in root.rglob("*") if p.is_file()}


@pytest.mark.parametrize("mode", ["ingest", "refine", "query"])
def test_missing_navigation_fails(tmp_path: Path, mode: str) -> None:
    root = vault(tmp_path)
    (root / "index.md").unlink()
    assert main([mode, "--root", str(root)]) == 1


@pytest.mark.parametrize(
    "mode,arguments", [("ingest", []), ("query", []), ("query", ["--query", "absent"])]
)
def test_missing_evidence_fails(tmp_path: Path, mode: str, arguments: list[str]) -> None:
    assert main([mode, "--root", str(vault(tmp_path)), *arguments]) == 1


def test_broken_link_and_duplicate_candidates(tmp_path: Path) -> None:
    root = vault(tmp_path)
    original = root / "resources" / "evidence.md"
    (root / "areas" / "evidence.md").write_bytes(original.read_bytes())
    assert main(["refine", "--root", str(root)]) == 0
    original.write_text(original.read_text() + "[[missing]]\n")
    assert main(["refine", "--root", str(root)]) == 1


def test_repository_standard_skills() -> None:
    skills = Path("skills")
    expected = {"brain-ingest", "brain-query", "brain-refine", "local-check"}
    assert expected <= {path.parent.name for path in skills.glob("*/SKILL.md")}

    errors, pending = validate(skills, Path("brain"))
    assert not errors
    assert not pending
