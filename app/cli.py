"""Local CLI for ledger operations on explicitly disposable demo databases."""

import argparse
import os
import re
import sys
from pathlib import Path
from tempfile import gettempdir

from app.application.ledger import LedgerError, LedgerService
from app.providers.interfaces import StorageError
from app.providers.sqlite import SQLiteProvider


def _demo_database() -> Path:
    configured = os.environ.get("LEDGER_DATABASE")
    if os.environ.get("ALLOW_SEEDING") != "true" or os.environ.get("LEDGER_ENV") != "demo":
        raise ValueError("Seed requires ALLOW_SEEDING=true and LEDGER_ENV=demo")
    if not configured:
        raise ValueError("Set LEDGER_DATABASE to an initialized temporary demo database")
    database = Path(configured).resolve()
    if not database.is_file() or not database.is_relative_to(Path(gettempdir()).resolve()):
        raise ValueError(
            "Seed requires an initialized database under the system temporary directory"
        )
    return database


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    seed = commands.add_parser("seed", help="Fund a new wallet in a disposable database")
    seed.add_argument("--wallet", required=True)
    seed.add_argument("--amount", required=True, type=int, help="Positive minor units")
    args = parser.parse_args(argv)
    try:
        if re.fullmatch(r"[A-Za-z0-9_-]{1,128}", args.wallet) is None:
            raise ValueError("Invalid wallet identifier")
        provider = SQLiteProvider(str(_demo_database()))
        response = LedgerService(provider).seed(args.wallet, args.amount)
    except (ValueError, LedgerError, StorageError) as error:
        print(f"Seed failed: {error}", file=sys.stderr)
        return 1
    print(response.body)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
