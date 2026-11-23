"""Generate a Markdown changelog from Conventional Commit subjects."""

import argparse
import re
import subprocess
from collections import defaultdict

from tools.commitlint import is_conventional

TAG = re.compile(r"v(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)", re.ASCII)
GROUPS = {
    "feat": "Features",
    "fix": "Fixes",
    "perf": "Performance",
    "docs": "Documentation",
    "test": "Tests",
    "ci": "Continuous integration",
    "cd": "Releases",
}


def git(*args: str) -> str:
    return subprocess.run(
        ["git", *args], check=True, capture_output=True, text=True, encoding="utf-8"
    ).stdout


def version(tag: str) -> tuple[int, ...]:
    match = TAG.fullmatch(tag)
    return tuple(map(int, match.groups())) if match else ()


def render(tag: str) -> str:
    current = version(tag)
    prior_tags = [
        candidate
        for candidate in git("tag", "--merged", "HEAD", "--list", "v*").splitlines()
        if version(candidate) and version(candidate) < current
    ]
    previous = max(prior_tags, key=version, default="")
    revision = f"{previous}..HEAD" if previous else "HEAD"
    entries: dict[str, list[str]] = defaultdict(list)
    for line in git("log", "--no-merges", "--format=%h%x09%s", revision, "--").splitlines():
        commit, _, subject = line.partition("\t")
        if is_conventional(subject):
            prefix, _, description = subject.partition(": ")
            kind = prefix.partition("(")[0].removesuffix("!")
            group = GROUPS.get(kind, "Maintenance")
            breaking = "**Breaking:** " if prefix.endswith("!") else ""
            entries[group].append(f"- {breaking}{description} (`{commit}`)")
    sections = [f"# Changelog\n\n## {tag}"]
    for group, bullets in entries.items():
        sections.append(f"### {group}\n\n" + "\n".join(bullets))
    if not entries:
        sections.append("No Conventional Commits in this release range.")
    return "\n\n".join(sections)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag", required=True)
    args = parser.parse_args(argv)
    if not version(args.tag):
        parser.error("tag must match vMAJOR.MINOR.PATCH")
    print(render(args.tag))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
