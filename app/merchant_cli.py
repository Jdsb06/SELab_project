"""Local metadata-only merchant provisioning and credential lifecycle CLI."""

import argparse
import json
import os
import re
import sys
from dataclasses import asdict
from pathlib import Path

from app.application.ledger import LedgerError
from app.extensions.config import ExtensionConfig
from app.extensions.merchants import MerchantService
from app.providers.interfaces import StorageError
from app.providers.sqlite import SQLiteProvider


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    provision = commands.add_parser("provision")
    provision.add_argument("--name", required=True)
    provision.add_argument("--currency", choices=("INR", "USD"), required=True)
    for command in ("rotate", "revoke"):
        sub = commands.add_parser(command)
        sub.add_argument("--merchant", required=True)
        sub.add_argument("--key-id", required=True)
    args = parser.parse_args(argv)
    try:
        if (
            "merchants"
            not in ExtensionConfig.parse(os.environ.get("LEDGER_EXTENSIONS", "")).enabled
        ):
            raise ValueError("Enable merchants before local provisioning")
        database = Path(os.environ.get("LEDGER_DATABASE", "ledger.sqlite"))
        if not database.is_file():
            raise ValueError("Use an initialized ledger database")
        service = MerchantService(SQLiteProvider(str(database)))
        if args.command == "provision":
            output = service.provision(
                args.name, args.currency, os.environ.get("LEDGER_MERCHANT_KEY", "")
            )
        else:
            if any(
                re.fullmatch(r"[A-Za-z0-9_-]{1,128}", value) is None
                for value in (args.merchant, args.key_id)
            ):
                raise ValueError("Invalid merchant or credential identifier")
            if args.command == "rotate":
                output = asdict(
                    service.rotate(
                        args.merchant, args.key_id, os.environ.get("LEDGER_MERCHANT_KEY", "")
                    )
                )
            else:
                service.revoke(args.key_id, args.merchant)
                output = {"id": args.key_id, "status": "revoked"}
    except (ValueError, LedgerError, StorageError):
        print(
            "Merchant command failed; check configuration, identifiers and credential.",
            file=sys.stderr,
        )
        return 1
    print(json.dumps(output))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
