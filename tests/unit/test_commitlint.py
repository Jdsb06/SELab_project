import subprocess
from pathlib import Path

import pytest

from tools import commitlint


@pytest.mark.parametrize("subject", ["ci: verify pushes", "feat(api)!: add endpoint", "cd: ship"])
def test_accepts_conventional_subject(subject: str) -> None:
    assert commitlint.is_conventional(subject)


@pytest.mark.parametrize("subject", ["Fix things", "foo: fix", "feat: ", "test(): empty scope"])
def test_rejects_invalid_subject(subject: str) -> None:
    assert not commitlint.is_conventional(subject)


def test_commit_message_hook_returns_a_failure_for_invalid_subject(tmp_path: Path) -> None:
    message = tmp_path / "COMMIT_EDITMSG"
    message.write_text("Update things\n\nDescription\n", encoding="utf-8")
    assert commitlint.main(["--message-file", str(message)]) == 1
    message.write_text("# comment\n\nfix: handle a retry\n", encoding="utf-8")
    assert commitlint.main(["--message-file", str(message)]) == 0


def test_revision_checks_all_non_merge_commits(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    subprocess.run(["git", "init", "--quiet"], check=True)
    git = ["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid"]
    subprocess.run([*git, "commit", "--quiet", "--allow-empty", "-m", "chore: start"], check=True)
    assert commitlint.main(["--revision", "HEAD"]) == 0
    assert commitlint.main(["--revision", "HEAD..HEAD"]) == 0
    subprocess.run([*git, "commit", "--quiet", "--allow-empty", "-m", "Invalid"], check=True)
    assert commitlint.main(["--revision", "HEAD^..HEAD"]) == 1
