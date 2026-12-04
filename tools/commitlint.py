"""Validate Conventional Commit subjects locally and in CI."""

import argparse
import re
import subprocess
from pathlib import Path

from tools.commit_history import skip_release_exception

SUBJECT = re.compile(
    r"(?:feat|fix|docs|style|refactor|perf|test|build|ci|cd|chore|revert)"
    r"(?:\([a-z0-9][a-z0-9._/-]*\))?!?: \S.*"
)


def is_conventional(subject: str) -> bool:
    return SUBJECT.fullmatch(subject) is not None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--message-file", type=Path)
    source.add_argument("--revision", help="Git revision or range")
    parser.add_argument(
        "--release-history",
        action="store_true",
        help="Apply the recorded exceptions for the release tag's history audit",
    )
    args = parser.parse_args(argv)
    if args.release_history and not args.revision:
        parser.error("--release-history requires --revision")
    if args.message_file:
        lines = args.message_file.read_text(encoding="utf-8").splitlines()
        entries = [
            (
                "",
                "message",
                next((line for line in lines if line.strip() and not line.startswith("#")), ""),
            )
        ]
    else:
        result = subprocess.run(
            [
                "git",
                "log",
                "--no-merges",
                "--format=%H %h %s",
                "-z",
                "--end-of-options",
                args.revision,
                "--",
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        entries = []
        for entry in result.stdout.removesuffix("\0").split("\0"):
            if entry:
                commit, location, subject = entry.split(" ", 2)
                entries.append((commit, location, subject))
    failures = [
        f"{location}: invalid Conventional Commit subject: {subject!r}"
        for commit, location, subject in entries
        if not skip_release_exception(commit, args.release_history) and not is_conventional(subject)
    ]
    for failure in failures:
        print(failure)
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
