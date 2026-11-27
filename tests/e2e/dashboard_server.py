"""Disposable browser-test server. Never shipped in the runtime wheel."""

import os
from pathlib import Path
from tempfile import TemporaryDirectory

import uvicorn
from pydantic import BaseModel


class SeedFixture(BaseModel):
    wallet: str
    amount: int


def main() -> None:
    with TemporaryDirectory(prefix="dashboard-e2e-") as directory:
        os.environ.update(
            LEDGER_DATABASE=str(Path(directory) / "ledger.sqlite"),
            EXT_DASHBOARD="true",
            LEDGER_EXTENSIONS="merchants,payments,fees,refunds",
            LEDGER_ADMIN_KEY="test-only-dashboard-admin",
        )
        from app.main import app

        @app.post("/_fixture/seed", include_in_schema=False)
        def seed(body: SeedFixture) -> dict[str, str]:
            app.state.ledger.seed(body.wallet, body.amount)
            return {"status": "seeded"}

        @app.post("/_fixture/corrupt", include_in_schema=False)
        def corrupt() -> dict[str, str]:
            from app.providers.sqlite import SQLiteProvider

            with SQLiteProvider(os.environ["LEDGER_DATABASE"]).connect() as connection:
                connection.execute("UPDATE accounts SET balance=balance+1 WHERE kind='USER_WALLET'")
            return {"status": "corrupted"}

        uvicorn.run(app, host="127.0.0.1", port=8011, access_log=False)


if __name__ == "__main__":
    main()
