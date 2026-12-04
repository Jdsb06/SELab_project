import os
import shlex
import subprocess
import sys
from pathlib import Path


def test_rehearsal_after_release_keeps_the_published_tag(tmp_path: Path) -> None:
    root = Path(__file__).resolve().parents[2]
    repo = tmp_path / "ledger"
    repo.mkdir()

    def git(*args: str) -> str:
        return subprocess.check_output(["git", "-C", str(repo), *args], text=True).strip()

    git("init", "-q")
    scripts = repo / "scripts"
    scripts.mkdir()
    for name in ("rehearse-release.sh", "release.sh", "ci-revision.sh"):
        (scripts / name).write_bytes((root / "scripts" / name).read_bytes())
    help_dir = repo / "docs/help"
    help_dir.mkdir(parents=True)
    (help_dir / "README.md").touch()
    (repo / ".gitignore").write_text(".venv/\n")
    (repo / "pyproject.toml").write_text('[project]\nversion = "1.0.0"\n')
    git("add", ".")
    git(
        "-c",
        "commit.gpgsign=false",
        "-c",
        "user.name=Test",
        "-c",
        "user.email=test@example.invalid",
        "commit",
        "-qm",
        "chore: release baseline",
    )
    published = git("rev-parse", "HEAD")
    git("-c", "tag.gpgsign=false", "tag", "v1.0.0")
    git(
        "-c",
        "commit.gpgsign=false",
        "-c",
        "user.name=Test",
        "-c",
        "user.email=test@example.invalid",
        "commit",
        "--allow-empty",
        "-qm",
        "docs: update",
    )

    # Stub the package setup and test commands so this only exercises Git and the release scripts.
    make = tmp_path / "make"
    make.write_text(
        "#!/bin/bash\n"
        "if [[ $1 == setup ]]; then\n"
        "  mkdir -p .venv/bin\n"
        "  cat > .venv/bin/python <<'PYTHON'\n"
        "#!/bin/bash\n"
        f'[[ $1 != -c ]] || exec {shlex.quote(sys.executable)} "$@"\n'
        "PYTHON\n"
        "  chmod +x .venv/bin/python\n"
        "fi\n",
        encoding="utf-8",
    )
    make.chmod(0o755)
    result = subprocess.run(
        ["bash", "scripts/rehearse-release.sh"],
        cwd=repo,
        env={**os.environ, "PATH": f"{tmp_path}:{os.environ['PATH']}"},
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0, result.stdout + result.stderr
    assert f"v1.0.0 is already published from {published}" in result.stdout
    assert git("rev-parse", "refs/tags/v1.0.0^{commit}") == published
