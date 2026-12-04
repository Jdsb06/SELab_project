"""Check each non-merge commit or the Git index for complete help evidence."""

import argparse
import re
import subprocess
from datetime import date
from pathlib import PurePosixPath

from tools.commit_history import skip_release_exception
from tools.help_format import HELP_DIR, NAME, SECTIONS


def git_text(*args: str) -> str:
    return subprocess.run(
        ["git", *args], check=True, capture_output=True, text=True, encoding="utf-8"
    ).stdout


def check_file(path: str, body: str) -> list[str]:
    name = NAME.fullmatch(PurePosixPath(path).name)
    try:
        if name is None or name["seq"] == "00":
            raise ValueError
        date.fromisoformat(name["date"])
    except ValueError:
        return [f"{path}: expected YYYY-MM-DD-NN-type-slug.md"]
    sections = re.split(r"(?m)^## (.+?)\s*$", re.sub(r"<!--.*?-->", "", body, flags=re.S))
    if tuple(sections[1::2]) != SECTIONS:
        return [f"{path}: expected the eight numbered headings in order"]
    return [
        f"{path}: incomplete section {heading}"
        for heading, content in zip(sections[1::2], sections[2::2], strict=True)
        if not content.strip() or re.search(r"(?m)^\s*TODO:", content)
    ]


def check_tree(commit: str | None) -> list[str]:
    diff = (
        ["diff-tree", "--root", "--no-commit-id", "-r", commit] if commit else ["diff", "--cached"]
    )
    added = git_text(
        *diff, "--name-only", "--diff-filter=A", "--no-renames", "-z", "--", HELP_DIR
    ).split("\0")
    files = [path for path in added if path.endswith(".md") and path != f"{HELP_DIR}/README.md"]
    if len(files) != 1:
        return [f"expected exactly one added help file, found {len(files)}"]
    path = files[0]
    if PurePosixPath(path).parent.as_posix() != HELP_DIR:
        return [f"{path}: help files must be directly under {HELP_DIR}"]
    return check_file(path, git_text("show", f"{commit or ''}:{path}"))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--staged", action="store_true")
    mode.add_argument("--revision", help="Git revision or range (e.g. origin/main..HEAD)")
    parser.add_argument(
        "--release-history",
        action="store_true",
        help="Apply the recorded exceptions for the release tag's history audit",
    )
    args = parser.parse_args(argv)
    if args.release_history and not args.revision:
        parser.error("--release-history requires --revision")
    commits: list[str | None] = [None]
    if args.revision:
        commits = list(
            git_text(
                "rev-list", "--no-merges", "--end-of-options", args.revision, "--"
            ).splitlines()
        )
    commits = [
        commit
        for commit in commits
        if not skip_release_exception(commit or "", args.release_history)
    ]
    failed = False
    for commit in commits:
        for failure in check_tree(commit):
            print(f"{commit or 'staged'}: {failure}")
            failed = True
    if not failed:
        print(f"Help files passed for {len(commits)} {'change' if args.staged else 'commits'}.")
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
