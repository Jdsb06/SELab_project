"""Explicit extension activation; no dynamic imports or external effects."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ExtensionConfig:
    enabled: frozenset[str]

    @classmethod
    def parse(cls, value: str) -> "ExtensionConfig":
        names = frozenset(part.strip() for part in value.split(",") if part.strip())
        if names - {"merchants", "payments"}:
            raise ValueError("Unknown or unimplemented extension")
        if "payments" in names and "merchants" not in names:
            raise ValueError("Payments require merchants")
        return cls(names)


def feature_for_path(path: str) -> str | None:
    if path.startswith(("/v1/admin/api-keys", "/v1/merchants/")):
        return "merchants"
    if path.startswith("/v1/payment-intents"):
        return "refunds" if path.endswith("/refunds") else "payments"
    if path.startswith("/v1/admin/fees"):
        return "fees"
    if path.startswith("/v1/payouts"):
        return "payouts"
    if path.startswith(("/v1/events", "/v1/webhook-endpoints")):
        return "webhooks"
    if path.startswith("/v1/wallets/") and path.endswith("/transactions"):
        return "history"
    return None
