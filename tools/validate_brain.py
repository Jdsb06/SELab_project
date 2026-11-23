"""Validate the human-owned PARA vault without modifying it."""

import argparse
import re
from datetime import date
from pathlib import Path

import yaml

from tools.frontmatter import (
    PENDING,
    WIKILINK,
    metadata,
    nonblank,
    report,
    resolve_link,
    string_list,
)


def validate(root: Path, schema_path: Path) -> tuple[list[str], list[str]]:
    schema = yaml.safe_load(schema_path.read_text(encoding="utf-8"))
    errors = [
        f"{root / name}: missing PARA folder"
        for name in schema["directories"]
        if not (root / name).is_dir()
    ]
    pending = [
        f"{root / name}: {PENDING} create the vault entry"
        for name in schema["navigation"]
        if not (root / name).is_file()
    ]
    files = sorted(root.rglob("*.md"))
    navigation = {root / name for name in schema["navigation"]}
    requirement = re.compile(schema["requirement_pattern"])
    for path in files:
        text = path.read_text(encoding="utf-8")
        if re.search(rf"(?m)^\s*{PENDING}", text):
            pending.append(f"{path}: a human follow-up is pending")
        for link in WIKILINK.findall(text):
            if not resolve_link(link, root, files, path):
                errors.append(f"{path}: unresolved or ambiguous link [[{link}]]")
        if path in navigation:
            continue
        try:
            data = metadata(text)
        except (ValueError, yaml.YAMLError):
            errors.append(f"{path}: invalid or missing YAML frontmatter")
            continue
        missing = set(schema["required"]) - data.keys()
        if missing:
            errors.append(f"{path}: missing metadata {', '.join(sorted(missing))}")
            continue
        if not nonblank(data["title"]) or data["type"] not in schema["note_types"]:
            errors.append(f"{path}: invalid title or note type")
        try:
            date.fromisoformat(str(data["created"]))
        except ValueError:
            errors.append(f"{path}: created must be an ISO date")
        requirements = data["requirements"]
        if not string_list(requirements, empty=True) or any(
            not requirement.fullmatch(value) for value in requirements
        ):
            errors.append(f"{path}: invalid requirement IDs")
        if not string_list(data["sources"]):
            errors.append(f"{path}: sources must contain at least one source")
    return errors, pending


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("brain"))
    parser.add_argument(
        "--schema", type=Path, default=Path(__file__).with_name("brain_schema.yaml")
    )
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args(argv)
    errors, pending = validate(args.root, args.schema)
    return report(errors, pending, strict=args.strict)


if __name__ == "__main__":
    raise SystemExit(main())
