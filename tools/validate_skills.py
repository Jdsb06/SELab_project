"""Validate repository skill metadata and its citations."""

import argparse
import re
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

TEXT_FIELDS = ("description", "trigger", "expected_output", "pass_fail")
NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


def validate(root: Path, brain: Path) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    pending: list[str] = []
    if not root.is_dir():
        return [f"{root}: missing skills directory"], pending
    notes = sorted(brain.rglob("*.md"))
    for path in sorted(root.glob("*/SKILL.md")):
        try:
            body = path.read_text(encoding="utf-8")
            data = metadata(body)
        except (ValueError, yaml.YAMLError):
            errors.append(f"{path}: invalid or missing YAML frontmatter")
            continue
        if data.get("name") != path.parent.name or not NAME.fullmatch(path.parent.name):
            errors.append(f"{path}: name must match the lowercase skill directory")
        # Agent Skills standard fields stay in frontmatter; project workflow
        # criteria may live in the Markdown body. Keep legacy metadata readable.
        if "metadata" in data:
            headings = {
                "trigger": "Trigger:",
                "expected_output": "Expected output:",
                "pass_fail": "Pass/fail:",
            }
            for field, heading in headings.items():
                match = re.search(rf"(?m)^{re.escape(heading)} (.+)$", body)
                data[field] = match[1] if match else None
            data["steps"] = re.findall(r"(?m)^\d+\. (.+)$", body)
            data["brain_refs"] = re.findall(r"(?m)^Brain citation: (.+)$", body)
        for field in TEXT_FIELDS:
            if not nonblank(data.get(field)):
                errors.append(f"{path}: {field} must be non-empty text")
        if not string_list(data.get("steps")):
            errors.append(f"{path}: steps must be a non-empty ordered list")
        refs = data.get("brain_refs")
        if not string_list(refs):
            errors.append(f"{path}: brain_refs must be a non-empty list")
            continue
        for ref in refs:
            if ref.startswith(PENDING) and ref.removeprefix(PENDING).strip():
                pending.append(f"{path}: {ref}")
                continue
            link = WIKILINK.fullmatch(ref)
            if not link or not resolve_link(link[1], brain, notes):
                errors.append(f"{path}: unresolved brain citation {ref!r}")
    return errors, pending


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("skills"))
    parser.add_argument("--brain", type=Path, default=Path("brain"))
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args(argv)
    errors, pending = validate(args.root, args.brain)
    return report(errors, pending, strict=args.strict)


if __name__ == "__main__":
    raise SystemExit(main())
