"""Require a checked-in test link for each applicable SRS requirement."""

import argparse
import re
import subprocess
from collections import defaultdict
from pathlib import Path
from urllib.parse import unquote, urlsplit

REQUIREMENT = re.compile(r"\b(?:FR|NFR|SK|TQ|EXT)-\d+\b")
LINK = re.compile(r"\[[^\]]+\]\(([^)\s]+)\)")


def requirements(pdf_text: str, amendment: str) -> set[str]:
    """Ignore appendix cross-references and read the additive requirements separately."""
    body, boundary, _ = pdf_text.rpartition("Appendix B Analysis Models")
    if not boundary:
        raise ValueError("SRS Appendix B heading was not found")
    baseline = set(REQUIREMENT.findall(body))
    if not {"FR", "NFR", "SK", "TQ"} <= {item.split("-")[0] for item in baseline}:
        raise ValueError("SRS extraction did not contain all baseline requirement families")
    extension = re.findall(r"^(?:\|\s*|#{1,6}\s+)(EXT-\d+)\b", amendment, re.MULTILINE)
    if not extension:
        raise ValueError("No extension requirements found in the amendment")
    return baseline.union(extension)


def audit(root: Path, required: set[str], matrix: str) -> list[str]:
    rows: dict[str, list[str]] = defaultdict(list)
    test_column = None
    for line in matrix.splitlines():
        if not line.startswith("|"):
            test_column = None
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if cells[0] == "Requirement" and "Test" in cells:
            test_column = cells.index("Test")
        elif test_column is not None and (match := REQUIREMENT.match(cells[0])):
            rows[match[0]].append(cells[test_column] if len(cells) > test_column else "")

    failures = []
    for ident in sorted(required, key=lambda item: (item.split("-")[0], int(item.split("-")[1]))):
        candidates = rows.get(ident, [])
        if len(candidates) > 1:
            failures.append(f"{ident}: duplicate traceability rows")
        elif not candidates:
            failures.append(f"{ident}: missing traceability row")
        elif not any(test_link(root, link) for link in LINK.findall(candidates[0])):
            failures.append(f"{ident}: no existing test file linked from the Test column")
    for ident in sorted(rows.keys() - required):
        failures.append(f"{ident}: row has no matching SRS requirement")
    return failures


def test_link(root: Path, link: str) -> bool:
    url = urlsplit(link)
    if url.scheme or url.netloc:
        return False
    path = (root / "docs" / unquote(url.path)).resolve()
    backend = path.is_relative_to(root / "tests") and path.match("test_*.py")
    frontend = path.is_relative_to(root / "frontend") and any(
        path.match(pattern) for pattern in ("*.test.ts", "*.test.tsx", "*.spec.ts")
    )
    return (backend or frontend) and path.is_file()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    root = args.root.resolve()
    srs = root / "docs" / "srs"
    try:
        result = subprocess.run(
            ["pdftotext", "-layout", str(srs / "Financial_Ledger_SRS_2.pdf"), "-"],
            capture_output=True,
            text=True,
            check=True,
        )
        required = requirements(
            result.stdout, (srs / "SRS-1.2-amendment.md").read_text(encoding="utf-8")
        )
        failures = audit(
            root, required, (root / "docs" / "traceability.md").read_text(encoding="utf-8")
        )
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f"Traceability audit could not read its inputs ({error}).")
        return 1
    for failure in failures:
        print(failure)
    print(f"{len(required)} SRS requirements checked, {len(failures)} traceability issues.")
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
