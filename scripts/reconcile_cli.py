"""Reconcile an existing SQLite ledger using local database permissions."""

import argparse
import json
import os
import sys
from dataclasses import asdict

from app.application.reconciliation import ReconciliationFailed, reconcile
from app.providers.sqlite import SQLiteProvider


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--database",
        default=os.environ.get("LEDGER_DATABASE", "ledger.sqlite"),
        help="Existing ledger path (defaults to LEDGER_DATABASE or ledger.sqlite)",
    )
    args = parser.parse_args(argv)
    try:
        report = reconcile(SQLiteProvider(args.database))
    except ReconciliationFailed as error:
        print(str(error), file=sys.stderr)
        return 2
    print(json.dumps(asdict(report)))
    return 0 if report.status == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(main())
