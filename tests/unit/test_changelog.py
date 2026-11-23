import subprocess
from pathlib import Path

import pytest

from tools import changelog


def test_changelog_includes_conventional_changes_after_previous_tag(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.chdir(tmp_path)
    subprocess.run(["git", "init", "--quiet"], check=True)
    git = ["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid"]
    for subject in ("Initial README", "feat: old change"):
        subprocess.run([*git, "commit", "--quiet", "--allow-empty", "-m", subject], check=True)
    subprocess.run(["git", "tag", "v0.1.0"], check=True)
    subprocess.run(["git", "tag", "v0.1.0-test"], check=True)
    assert changelog.main(["--tag", "v0.1.0"]) == 0
    first = capsys.readouterr().out
    assert "old change" in first
    assert "Initial README" not in first
    for subject in ("feat(api)!: add health", "fix: retain reports", "cd: publish image"):
        subprocess.run([*git, "commit", "--quiet", "--allow-empty", "-m", subject], check=True)
    assert changelog.main(["--tag", "v0.2.0"]) == 0
    notes = capsys.readouterr().out
    assert "v0.2.0" in notes
    assert "add health" in notes
    assert "retain reports" in notes
    assert "publish image" in notes
    assert "old change" not in notes
    assert changelog.main(["--tag", "v0.0.1"]) == 0


def test_changelog_rejects_invalid_tag() -> None:
    with pytest.raises(SystemExit) as error:
        changelog.main(["--tag", "v01.2.3"])
    assert error.value.code == 2
