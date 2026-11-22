from pathlib import Path

from tools import validate_brain, validate_skills

SCHEMA = Path(__file__).resolve().parents[2] / "tools/brain_schema.yaml"
PARA = ("inbox", "projects", "areas", "resources", "archive")


def note(title: str = "Atomic writes") -> str:
    return f"""---
title: {title}
type: research
created: 2026-11-22
requirements: [FR-3, NFR-2]
sources: ['Financial Ledger SRS v1.1, section 4.3']
---
# Transactions

Use one protected transaction.
"""


def skill(root: Path, refs: str) -> Path:
    path = root / "brain-ingest" / "SKILL.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        f"""---
name: brain-ingest
description: Add sourced research
trigger: A human needs to record a decision.
steps: [Review the source, Save the note]
expected_output: A linked note
pass_fail: Pass if sources resolve.
brain_refs:
  - {refs}
---
Follow the ordered workflow.
""",
        encoding="utf-8",
    )
    return path


def test_brain_bootstrap_and_strict_mode(tmp_path: Path) -> None:
    for directory in PARA:
        (tmp_path / directory).mkdir()
    args = ["--root", str(tmp_path), "--schema", str(SCHEMA)]
    assert validate_brain.main(args) == 0
    assert validate_brain.main([*args, "--strict"]) == 1
    (tmp_path / "inbox").rmdir()
    assert validate_brain.main(args) == 1


def test_brain_schema_links_and_pending(tmp_path: Path) -> None:
    for directory in PARA:
        (tmp_path / directory).mkdir()
    args = ["--root", str(tmp_path), "--schema", str(SCHEMA)]
    ref = tmp_path / "resources/Atomic writes.md"
    ref.write_text(note(), encoding="utf-8")
    (tmp_path / "log.md").write_text("Human runs\n", encoding="utf-8")
    index = tmp_path / "index.md"
    index.write_text("[[resources/Atomic writes#Transactions|Atomicity]]\n", encoding="utf-8")
    assert validate_brain.main([*args, "--strict"]) == 0
    index.write_text("PENDING-HUMAN: update links\n", encoding="utf-8")
    assert validate_brain.main(args) == 0
    assert validate_brain.main([*args, "--strict"]) == 1
    index.write_text("[[Unknown]] [[Atomic writes#Missing]]\n", encoding="utf-8")
    ref.write_text(note().replace("FR-3", "BAD-3"), encoding="utf-8")
    issues, _ = validate_brain.validate(tmp_path, SCHEMA)
    assert len(issues) == 3
    ref.write_text("---\ninvalid YAML: [\n---\n", encoding="utf-8")
    assert validate_brain.main(args) == 1


def test_skill_schema_and_reference_resolution(tmp_path: Path) -> None:
    skills = tmp_path / "skills"
    vault = tmp_path / "vault"
    vault.mkdir()
    args = ["--root", str(skills), "--brain", str(vault)]
    pending = skill(skills, "'PENDING-HUMAN: add the first research note'")
    assert validate_skills.main(args) == 0
    assert validate_skills.main([*args, "--strict"]) == 1
    path = skill(skills, "'[[Atomic writes]]'")
    assert validate_skills.main(args) == 1
    (vault / "Atomic writes.md").write_text(note(), encoding="utf-8")
    assert validate_skills.main([*args, "--strict"]) == 0
    path.write_text(path.read_text().replace("name: brain-ingest", "name: other"), encoding="utf-8")
    assert validate_skills.main(args) == 1
    pending.write_text("No metadata", encoding="utf-8")
    assert validate_skills.main(args) == 1


def test_brain_rejects_missing_and_invalid_metadata(tmp_path: Path) -> None:
    for directory in PARA:
        (tmp_path / directory).mkdir()
    ref = tmp_path / "resources/test.md"
    ref.write_text(note().replace("title: Atomic writes\n", ""), encoding="utf-8")
    errors, _ = validate_brain.validate(tmp_path, SCHEMA)
    assert errors == [f"{ref}: missing metadata title"]
    ref.write_text(
        note()
        .replace("type: research", "type: draft")
        .replace("2026-11-22", "unparseable")
        .replace("sources: [", "sources: []\nold_sources: ["),
        encoding="utf-8",
    )
    errors, _ = validate_brain.validate(tmp_path, SCHEMA)
    assert len(errors) == 3
    ref.write_text(note() + "\nBlock ^evidence\n[[#^evidence]]\n", encoding="utf-8")
    assert validate_brain.validate(tmp_path, SCHEMA)[0] == []


def test_skill_rejects_wrong_field_shapes(tmp_path: Path) -> None:
    assert validate_skills.validate(tmp_path / "missing", tmp_path)[0]
    path = skill(tmp_path, "fake-reference")
    errors, _ = validate_skills.validate(tmp_path, tmp_path)
    assert len(errors) == 1
    text = path.read_text()
    path.write_text(
        text.replace("description: Add sourced research", "description: 17")
        .replace("steps: [Review the source, Save the note]", "steps: []")
        .replace("brain_refs:\n  - fake-reference", "brain_refs: []")
    )
    errors, _ = validate_skills.validate(tmp_path, tmp_path)
    assert len(errors) == 3
    path.write_text("---\n- not a mapping\n---\n")
    assert validate_skills.validate(tmp_path, tmp_path)[0]
