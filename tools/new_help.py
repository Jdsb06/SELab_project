"""Generate a commit help template and index from staged work."""

import argparse
import re
import subprocess
from datetime import UTC, date, datetime
from pathlib import Path

from tools.help_format import HELP_DIR, NAME, SECTIONS, SLUG

PROMPTS = (
    "List the changed files, functions, endpoints, or tables.",
    "Name the requirement IDs, problem, and rejected alternatives.",
    "Walk a teammate through the change from entry point to outcome.",
    "Record exact commands, tests, and observed or expected output.",
    "Describe failure modes and boundary conditions.",
    "Describe safe reversal of the code, configuration, and data, where applicable.",
    "Link requirement → issue → PR → test → skill → brain note.",
    "Give the owner letter and Conventional Commit message.",
)


def render_index(directory: Path) -> str:
    names = sorted(file.name for file in directory.glob("*.md") if NAME.fullmatch(file.name))
    return "# Commit help\n\n" + "".join(f"- [{name}]({name})\n" for name in names)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--index", action="store_true", help="Regenerate the help index only")
    mode.add_argument("--check-index", action="store_true", help="Check the existing index")
    parser.add_argument("--date", type=date.fromisoformat, default=datetime.now(UTC).date())
    parser.add_argument("kind", nargs="?")
    parser.add_argument("slug", nargs="?")
    args = parser.parse_args(argv)
    directory = Path(HELP_DIR)
    index = directory / "README.md"
    if args.check_index:
        if not index.is_file() or index.read_text(encoding="utf-8") != render_index(directory):
            print("The commit help index is stale. Run python -m tools.new_help --index.")
            return 1
        return 0
    directory.mkdir(parents=True, exist_ok=True)
    if not args.index:
        if not args.kind or not re.fullmatch("[a-z]+", args.kind):
            parser.error("kind must contain lowercase letters")
        if not args.slug or not re.fullmatch(SLUG, args.slug):
            parser.error("slug must be lowercase letters or digits separated by hyphens")
        stat = subprocess.run(
            ["git", "diff", "--cached", "--stat", "--"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
        if not stat:
            print("Stage the change before generating its help file.")
            return 1
        sequences = [
            int(match["seq"])
            for path in directory.glob(f"{args.date}-*.md")
            if (match := NAME.fullmatch(path.name))
        ]
        sequence = max(sequences, default=0) + 1
        if sequence > 99:
            parser.error("all 99 help numbers are in use for this date")
        target = directory / f"{args.date}-{sequence:02}-{args.kind}-{args.slug}.md"
        heading = args.slug.replace("-", " ").capitalize()
        sections = "\n\n".join(
            f"## {name}\n\nTODO: {prompt}" for name, prompt in zip(SECTIONS, PROMPTS, strict=True)
        )
        with target.open("x", encoding="utf-8") as output:
            output.write(f"# {heading}\n\n```text\n{stat}\n```\n\n{sections}\n")
        print(target)
    index.write_text(render_index(directory), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
