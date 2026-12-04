import subprocess
from pathlib import Path

import pytest

from tools import check_help, commit_history, commitlint, new_help
from tools.help_format import SECTIONS


def git(*args: str) -> None:
    subprocess.run(["git", *args], check=True, capture_output=True)


@pytest.fixture
def repository(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.chdir(tmp_path)
    git("init", "-q")
    git("config", "user.name", "Test")
    git("config", "user.email", "test@example.invalid")
    info = tmp_path / "app.py"
    info.write_text("value = 1\n", encoding="utf-8")
    git("add", "app.py")
    return tmp_path


def completed_help() -> str:
    return (
        "# Example\n\n"
        + "\n\n".join(f"## {heading}\n\nCompleted explanation." for heading in SECTIONS)
        + "\n"
    )


def test_generator_uses_staged_diff_and_increments_sequence(repository: Path) -> None:
    args = ["--date", "2026-11-22", "feat", "an-example"]
    assert new_help.main(args) == 0
    assert new_help.main(args) == 0
    directory = repository / "docs/help"
    first = directory / "2026-11-22-01-feat-an-example.md"
    second = directory / "2026-11-22-02-feat-an-example.md"
    assert "app.py" in first.read_text(encoding="utf-8")
    assert second.exists()
    index = directory / "README.md"
    assert second.name in index.read_text(encoding="utf-8")
    assert new_help.main(["--check-index"]) == 0
    index.write_text("stale", encoding="utf-8")
    assert new_help.main(["--check-index"]) == 1
    assert new_help.main(["--index"]) == 0


def test_rejects_generation_without_staged_changes(repository: Path) -> None:
    git("rm", "--cached", "app.py")
    assert new_help.main(["chore", "no-changes"]) == 1


def test_range_and_staged_require_exactly_one_completed_help(repository: Path) -> None:
    assert check_help.main(["--staged"]) == 1
    assert new_help.main(["--date", "2026-11-22", "test", "example"]) == 0
    directory = repository / "docs/help"
    help_file = directory / "2026-11-22-01-test-example.md"
    git("add", "docs/help")
    assert check_help.main(["--staged"]) == 1
    help_file.write_text(completed_help(), encoding="utf-8")
    assert check_help.main(["--staged"]) == 1
    git("add", "docs/help")
    assert check_help.main(["--staged"]) == 0
    git("commit", "-qm", "test: add implementation")
    assert check_help.main(["--revision", "HEAD"]) == 0
    assert check_help.main(["--revision", "HEAD..HEAD"]) == 0
    for sequence in ("02", "03"):
        (directory / f"2026-11-22-{sequence}-test-example.md").write_text(
            completed_help(), encoding="utf-8"
        )
    git("add", "docs/help")
    assert check_help.main(["--staged"]) == 1
    git("commit", "-qm", "test: demonstrate duplicate evidence")
    assert check_help.main(["--revision", "HEAD^..HEAD"]) == 1


def test_rejects_bad_name_and_empty_sections(repository: Path) -> None:
    directory = repository / "docs/help"
    directory.mkdir(parents=True)
    help_file = directory / "2026-02-31-01-docs-example.md"
    help_file.write_text(completed_help(), encoding="utf-8")
    git("add", "docs/help")
    assert check_help.main(["--staged"]) == 1
    git("rm", "--cached", str(help_file))
    valid = directory / "2026-11-22-01-docs-example.md"
    valid.write_text(completed_help().replace("Completed explanation.", ""), encoding="utf-8")
    git("add", str(valid))
    assert check_help.main(["--staged"]) == 1
    valid.write_text("# Missing headings\n", encoding="utf-8")
    git("add", str(valid))
    assert check_help.main(["--staged"]) == 1


@pytest.mark.parametrize(
    ("push_ref", "expected_subjects"),
    [
        ("refs/heads/topic", ["docs: topic contribution"]),
        ("refs/heads/main", ["Update old documentation"]),
    ],
)
def test_ci_revision_separates_topic_history_from_main(
    repository: Path,
    monkeypatch: pytest.MonkeyPatch,
    push_ref: str,
    expected_subjects: list[str],
) -> None:
    script = Path(__file__).resolve().parents[2] / "scripts/ci-revision.sh"
    git("commit", "-qm", "chore: initialize repository")
    base = check_help.git_text("rev-parse", "HEAD").strip()
    git("switch", "-qc", "mainline")
    git("commit", "--allow-empty", "-qm", "Update old documentation")
    git("update-ref", "refs/remotes/origin/main", "HEAD")

    if push_ref == "refs/heads/topic":
        git("switch", "-qc", "topic", base)
        git("commit", "--allow-empty", "-qm", "docs: topic contribution")
        before = check_help.git_text("rev-parse", "HEAD").strip()
        git("merge", "--no-ff", "-qm", "Merge main", "mainline")
    else:
        before = base

    monkeypatch.setenv("GITHUB_REF", push_ref)
    monkeypatch.setenv("PUSH_BEFORE_SHA", before)
    monkeypatch.delenv("PR_BASE_SHA", raising=False)
    monkeypatch.delenv("PR_HEAD_SHA", raising=False)
    revision = subprocess.check_output(["bash", script], cwd=repository, text=True).strip()
    subjects = check_help.git_text("log", "--no-merges", "--format=%s", revision).splitlines()
    assert subjects == expected_subjects


def test_release_history_excludes_only_recorded_commits(
    repository: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    git("commit", "-qm", "Legacy web edit")
    historical_sha = check_help.git_text("rev-parse", "HEAD").strip()
    checks = (check_help.main, commitlint.main)
    for check in checks:
        assert check(["--revision", "HEAD"]) == 1

    monkeypatch.setattr(commit_history, "RELEASE_EXCEPTIONS", frozenset({historical_sha}))
    for check in checks:
        assert check(["--revision", "HEAD", "--release-history"]) == 0
        assert check(["--revision", "HEAD"]) == 1

    git("commit", "--allow-empty", "-qm", "Another invalid web edit")
    for check in checks:
        assert check(["--revision", "HEAD", "--release-history"]) == 1
