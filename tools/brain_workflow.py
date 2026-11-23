"""Read-only procedure support. Humans author all vault changes and run logs."""

import argparse
from pathlib import Path

from tools.frontmatter import report
from tools.validate_brain import validate


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["ingest", "refine", "query"])
    parser.add_argument("--root", type=Path, default=Path("brain"))
    parser.add_argument("--query", default="")
    parser.add_argument("--source", default="")
    args = parser.parse_args(argv)
    errors, pending = validate(args.root, Path(__file__).with_name("brain_schema.yaml"))
    if report(errors, pending, strict=True):
        return 1
    if args.mode == "query":
        if not args.query.strip():
            print("FAIL: --query is required")
            return 1
        matches = []
        for path in sorted(args.root.rglob("*.md")):
            for number, line in enumerate(path.read_text().splitlines(), 1):
                if args.query.casefold() in line.casefold():
                    matches.append(f"{path}:{number}: {line}")
        print("\n".join(matches) if matches else "FAIL: no evidence; uncertainty remains")
        return int(not matches)
    if args.mode == "ingest" and not args.source.strip():
        print("FAIL: --source is required; human must inspect the source")
        return 1
    if args.mode == "refine":
        titles: dict[str, list[str]] = {}
        for path in sorted(args.root.rglob("*.md")):
            titles.setdefault(path.stem.casefold(), []).append(str(path))
        for paths in titles.values():
            if len(paths) > 1:
                print("Review duplicate candidates: " + ", ".join(paths))
    print("PASS preflight; human source review, vault edits, links and log still required")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
