"""Enforce Day 7 branch-coverage and mutation-score thresholds."""

import argparse
import json
from collections.abc import Mapping
from pathlib import Path
from typing import Any


def branch_scores(report: Mapping[str, Any]) -> tuple[float, float]:
    def score(covered: int, total: int) -> float:
        return 100 * covered / total if total else 0.0

    totals = report["totals"]
    domain = [
        row["summary"]
        for path, row in report["files"].items()
        if Path(path).parts[:2] == ("app", "domain")
    ]
    return (
        score(totals["covered_branches"], totals["num_branches"]),
        score(
            sum(row["covered_branches"] for row in domain),
            sum(row["num_branches"] for row in domain),
        ),
    )


def check(report: Mapping[str, Any], metric: str) -> bool:
    if metric == "branches":
        overall, domain = branch_scores(report)
        print(f"Branch coverage overall {overall:.2f}% (92%), domain {domain:.2f}% (95%).")
        return overall >= 92 and domain >= 95

    total, killed = report["total"], report["killed"]
    score = 100 * killed / total if total else 0.0
    print(f"Mutation score {score:.2f}% (80% required), {killed}/{total} killed.")
    return score >= 80


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("metric", choices=("branches", "mutation"))
    parser.add_argument("report", type=Path)
    args = parser.parse_args(argv)
    try:
        report = json.loads(args.report.read_text(encoding="utf-8"))
        return int(not check(report, args.metric))
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Could not verify quality report ({error}).")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
