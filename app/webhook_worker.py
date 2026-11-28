"""Run the simulated ledger's optional merchant outbox worker."""

import argparse
import os
from time import sleep

from app.extensions.config import ExtensionConfig
from app.extensions.webhooks import WebhookService
from app.providers.sqlite import SQLiteProvider
from app.providers.webhook_transport import PublicWebhookTransport


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--once", action="store_true", help="Process at most one due delivery.")
    args = parser.parse_args()
    config = ExtensionConfig.parse(
        os.environ.get("LEDGER_EXTENSIONS", ""), os.environ.get("LEDGER_PLATFORM_FEE_BPS", "0")
    )
    if "webhooks" not in config.enabled:
        parser.error("The webhooks extension is disabled.")
    provider = SQLiteProvider(os.environ.get("LEDGER_DATABASE", "ledger.sqlite"))
    provider.initialize()
    service = WebhookService(provider)
    transport = PublicWebhookTransport()
    try:
        while True:
            processed = service.run_once(transport)
            if args.once:
                break
            if not processed:
                sleep(1)
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
