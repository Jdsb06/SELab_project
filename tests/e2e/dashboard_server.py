"""Disposable browser-test server. Never shipped in the runtime wheel."""

import json
import os
import secrets
from pathlib import Path
from tempfile import TemporaryDirectory

import uvicorn
from pydantic import BaseModel

from app.providers.interfaces import WebhookTransport


class SeedFixture(BaseModel):
    wallet: str
    amount: int


class WalletFixture(BaseModel):
    wallet: str


class AcceptedReceiver(WebhookTransport):
    def send(self, url: str, body: bytes, headers: dict[str, str], timeout: float) -> int:
        return 202


def main() -> None:
    with TemporaryDirectory(prefix="dashboard-e2e-") as directory:
        os.environ.update(
            LEDGER_DATABASE=str(Path(directory) / "ledger.sqlite"),
            EXT_DASHBOARD="true",
            LEDGER_EXTENSIONS="merchants,payments,fees,refunds,payouts,history,webhooks",
            LEDGER_ADMIN_KEY="test-only-dashboard-admin",
        )
        from app.main import app

        @app.post("/_fixture/seed", include_in_schema=False)
        def seed(body: SeedFixture) -> dict[str, str]:
            app.state.ledger.seed(body.wallet, body.amount)
            return {"status": "seeded"}

        @app.post("/_fixture/corrupt", include_in_schema=False)
        def corrupt(body: WalletFixture) -> dict[str, str]:
            from app.providers.sqlite import SQLiteProvider

            with SQLiteProvider(os.environ["LEDGER_DATABASE"]).connect() as connection:
                connection.execute(
                    "UPDATE accounts SET balance=balance+1 WHERE id=? AND kind='USER_WALLET'",
                    (body.wallet,),
                )
            return {"status": "corrupted"}

        @app.post("/_fixture/merchant", include_in_schema=False)
        def merchant() -> dict[str, str]:
            key = "mk_" + secrets.token_urlsafe(32)
            merchant = app.state.merchants.provision("Browser shop", "INR", key)
            owner = merchant["merchant_id"]
            account = merchant["account_id"]
            os.environ[f"LEDGER_WEBHOOK_SECRET_{owner.upper()}"] = secrets.token_urlsafe(32)
            payer = app.state.ledger.create_wallet("INR")
            app.state.ledger.seed(payer.id, 1000)
            intent = json.loads(
                app.state.payments.create(owner, account, "INR", 600, "create").body
            )
            app.state.payments.confirm(owner, intent["id"], payer.id, "confirm")
            app.state.payments.capture(owner, intent["id"], "capture")
            app.state.webhooks.register(owner, "https://receiver.example/events", "register")
            return {"account": account, "key": key}

        @app.post("/_fixture/deliver", include_in_schema=False)
        def deliver() -> dict[str, str]:
            while app.state.webhooks.run_once(AcceptedReceiver()):
                pass
            return {"status": "drained"}

        uvicorn.run(
            app,
            host=os.environ.get("LEDGER_FIXTURE_BIND", "127.0.0.1"),
            port=8011,
            access_log=False,
        )


if __name__ == "__main__":
    main()
