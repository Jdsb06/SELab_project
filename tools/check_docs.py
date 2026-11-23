"""Render repository documentation and reject broken relative Markdown links."""

import re
from pathlib import Path

from markdown_it import MarkdownIt


def main() -> int:
    parser = MarkdownIt("commonmark").enable("table")
    output = Path("dist/docs")
    files = [Path("README.md"), *sorted(Path("docs").rglob("*.md"))]
    failures: list[str] = []
    for path in files:
        source = path.read_text(encoding="utf-8")
        clean = re.sub(r"```[\s\S]*?```", "", source)
        for target in re.findall(r"\[[^\]]*\]\(([^)]+)\)", clean):
            if "://" in target or target.startswith("#"):
                continue
            destination = target.split("#", 1)[0]
            if not (path.parent / destination).is_file():
                failures.append(f"{path}: broken link {target}")
        rendered = output / path.with_suffix(".html")
        rendered.parent.mkdir(parents=True, exist_ok=True)
        rendered.write_text(parser.render(source), encoding="utf-8")
    if failures:
        print("\n".join(failures))
        return 1
    print(f"PASS rendered {len(files)} Markdown documents; relative links resolve")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
