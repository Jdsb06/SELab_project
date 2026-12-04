"""Render repository documentation and reject broken relative Markdown links."""

import re
from pathlib import Path
from typing import cast
from urllib.parse import unquote, urlsplit

from markdown_it import MarkdownIt


def render_page(parser: MarkdownIt, source: str, path: Path, pages: set[Path]) -> str:
    env: dict[str, object] = {}
    tokens = parser.parse(source, env)
    for block in tokens:
        for link in block.children or []:
            if link.type != "link_open":
                continue
            href = link.attrGet("href")
            if not isinstance(href, str):
                continue
            target = urlsplit(href)
            if target.scheme or target.netloc or not target.path.endswith(".md"):
                continue
            if (path.parent / unquote(target.path)).resolve() in pages:
                link.attrSet("href", target._replace(path=f"{target.path[:-3]}.html").geturl())
    return cast(str, parser.renderer.render(tokens, parser.options, env))


def main() -> int:
    parser = MarkdownIt("commonmark").enable("table")
    output = Path("dist/docs")
    files = [Path("README.md"), *sorted(Path("docs").rglob("*.md"))]
    pages = {path.resolve() for path in files}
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
        rendered.write_text(render_page(parser, source, path, pages), encoding="utf-8")
    if failures:
        print("\n".join(failures))
        return 1
    print(f"PASS rendered {len(files)} Markdown documents; relative links resolve")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
