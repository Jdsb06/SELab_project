"""Reject binary floating-point syntax in domain code."""

import ast
from pathlib import Path


def violations(root: Path) -> list[tuple[Path, int]]:
    found: set[tuple[Path, int]] = set()
    for path in root.rglob("*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"), filename=str(path))):
            match node:
                case ast.Constant(value=value, lineno=line) if isinstance(value, float):
                    found.add((path, line))
                case (
                    ast.Name(id="float", lineno=line)
                    | ast.Attribute(attr="float", lineno=line)
                    | ast.alias(name="float", lineno=line)
                ):
                    found.add((path, line))
    return sorted(found)


def main() -> int:
    found = violations(Path("app/domain"))
    for path, line in found:
        print(f"{path}:{line}: binary floating-point is forbidden in the money domain")
    return int(bool(found))


if __name__ == "__main__":
    raise SystemExit(main())
