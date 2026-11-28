"""Bounded request accounting and redacted structured logs for extensions."""

import json
import logging
import re
from datetime import UTC, datetime
from math import ceil

LOGGER = logging.getLogger("ledger.extensions")


def configure_request_logging() -> None:
    if not LOGGER.hasHandlers():
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("%(message)s"))
        LOGGER.addHandler(handler)
    LOGGER.setLevel(logging.INFO)


class ExtensionLimits:
    def __init__(self, configured: str) -> None:
        if not re.fullmatch(r"[0-9]{1,5}", configured) or not 1 <= int(configured) <= 10_000:
            raise ValueError("LEDGER_EXTENSION_REQUESTS_PER_MINUTE must be between 1 and 10000")
        self.limit = int(configured)
        self.expires = 0.0
        self.counts: dict[str, int] = {}

    def charge(self, address: str, now: float) -> int | None:
        if now >= self.expires:
            self.counts.clear()
            self.expires = now + 60
        count = self.counts.get(address, 0)
        if count >= self.limit or (not count and len(self.counts) >= 4096):
            return ceil(self.expires - now)
        self.counts[address] = count + 1
        return None


def record_request(feature: str, method: str, status: int, request_id: str, elapsed: float) -> None:
    LOGGER.info(
        json.dumps(
            {
                "timestamp": datetime.now(UTC).isoformat(),
                "level": "INFO",
                "feature": feature,
                "method": method
                if method in ("GET", "POST", "DELETE", "HEAD", "OPTIONS")
                else "OTHER",
                "status": status,
                "request_id": request_id,
                "elapsed_ms": round(elapsed * 1000, 2),
            },
            separators=(",", ":"),
        )
    )
