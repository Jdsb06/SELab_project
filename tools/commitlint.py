"""Validate Conventional Commit subjects locally and in CI."""

import argparse
import re
import subprocess
from pathlib import Path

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
    args = parser.parse_args(argv)
    if args.message_file:
        lines = args.message_file.read_text(encoding="utf-8").splitlines()
        entries = [
            (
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
                "--format=%h %s",
                "-z",
                "--end-of-options",
                args.revision,
                "--",
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        entries = [
            (entry.partition(" ")[0], entry.partition(" ")[2])
            for entry in result.stdout.removesuffix("\0").split("\0")
            if entry
        ]
    failures = [
        f"{location}: invalid Conventional Commit subject: {subject!r}"
        for location, subject in entries
        if not is_conventional(subject)
    ]
    for failure in failures:
        print(failure)
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
