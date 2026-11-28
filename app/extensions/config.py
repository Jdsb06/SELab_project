"""Explicit extension activation; no dynamic imports or external effects."""

import re
from dataclasses import dataclass

from app.domain.fees import validate_basis_points


@dataclass(frozen=True)
class ExtensionConfig:
    enabled: frozenset[str]
    fee_bps: int = 0

    @classmethod
    def parse(cls, value: str, fee_bps: str = "0") -> "ExtensionConfig":
        names = frozenset(part.strip() for part in value.split(",") if part.strip())
        if names - {
            "merchants",
            "payments",
            "fees",
            "refunds",
            "payouts",
            "history",
            "webhooks",
            "observability",
        }:
            raise ValueError("Unknown or unimplemented extension")
        if "webhooks" in names and "merchants" not in names:
            raise ValueError("Webhooks require merchants")
        if "payouts" in names and "merchants" not in names:
            raise ValueError("Payouts require merchants")
        if "payments" in names and "merchants" not in names:
            raise ValueError("Payments require merchants")
        if "fees" in names and "payments" not in names:
            raise ValueError("Fees require payments")
        if "refunds" in names and "payments" not in names:
            raise ValueError("Refunds require payments")
        configured = 0
        if "fees" in names:
            if re.fullmatch(r"[0-9]{1,5}", fee_bps) is None:
                raise ValueError("Invalid fee basis points")
            configured = int(fee_bps)
            validate_basis_points(configured)
        return cls(names, configured)


def feature_for_path(path: str) -> str | None:
    if path.startswith(("/v1/admin/api-keys", "/v1/merchants/")):
        return "merchants"
    if path.startswith("/v1/payment-intents"):
        return "refunds" if path.endswith("/refunds") else "payments"
    if path.startswith("/v1/admin/fees"):
        return "fees"
    if path.startswith("/v1/payouts"):
        return "payouts"
    if path.startswith(("/v1/events", "/v1/webhook-endpoints", "/v1/webhook-deliveries")):
        return "webhooks"
    if path.startswith("/v1/merchant-accounts/"):
        return "history"
    if path.startswith("/v1/wallets/") and path.endswith("/transactions"):
        return "history"
    return None
