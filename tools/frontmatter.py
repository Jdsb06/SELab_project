"""Shared frontmatter and wikilink validation for repository Markdown."""

import re
from pathlib import Path
from typing import TypeGuard

import yaml

WIKILINK = re.compile(r"\[\[([^\[\]\n]+)\]\]")
FRONTMATTER = re.compile(r"\A---[ \t]*\n(.*?)\n---[ \t]*(?:\n|\Z)", re.S)
PENDING = "PENDING-HUMAN:"
HEADINGS = re.compile(r"(?m)^#{1,6} +(.+?)\s*$")


def metadata(text: str) -> dict[str, object]:
    match = FRONTMATTER.match(text)
    if not match:
        raise ValueError("missing YAML frontmatter")
    data = yaml.safe_load(match[1])
    if not isinstance(data, dict) or not all(isinstance(key, str) for key in data):
        raise ValueError("frontmatter must be a mapping with string keys")
    return data


def nonblank(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def string_list(value: object, *, empty: bool = False) -> TypeGuard[list[str]]:
    return isinstance(value, list) and (empty or bool(value)) and all(map(nonblank, value))


def resolve_link(link: str, root: Path, files: list[Path], current: Path | None = None) -> bool:
    target, _, anchor = link.partition("|")[0].partition("#")
    name = target.strip().removesuffix(".md")
    if name:
        qualified = [
            path for path in files if path.relative_to(root).with_suffix("").as_posix() == name
        ]
        relative = [
            path for path in files if current and path.with_suffix("") == current.parent / name
        ]
        matches = qualified or relative or [path for path in files if path.stem == name]
    else:
        matches = [current] if current else []
    if len(matches) != 1:
        return False
    if not anchor:
        return bool(name)
    content = matches[0].read_text(encoding="utf-8")
    if anchor.startswith("^"):
        return bool(re.search(rf"(?m)(?:^|\s){re.escape(anchor)}\s*$", content))
    return anchor.strip().casefold() in {
        heading.rstrip("# ").casefold() for heading in HEADINGS.findall(content)
    }


def report(errors: list[str], pending: list[str], *, strict: bool) -> int:
    for issue in errors:
        print(f"ERROR {issue}")
    for issue in pending:
        print(f"{'ERROR' if strict else 'WARNING'} {issue}")
    return int(bool(errors or (strict and pending)))
