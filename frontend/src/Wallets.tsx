import { useState } from "react";
import { Field, Panel, Result, useTask } from "./ui";
import { formatAmount } from "./money";
export function Wallets() {
    const task = useTask();
    const [id, setId] = useState("");
    const [currency, setCurrency] = useState("INR");
    const wallet = task.data as {
        id?: string;
        balance?: string;
        currency?: string;
    } | null;
    return (
        <div className="grid">
            <Panel title="Open a wallet">
                <p>A zero balance. A complete audit trail.</p>
                <label>
                    Currency
                    <select
                        value={currency}
                        onChange={(e) => setCurrency(e.target.value)}
                    >
                        <option>INR</option>
                        <option>USD</option>
                    </select>
                </label>
                <button
                    className="primary"
                    disabled={task.busy}
                    onClick={() =>
                        void task.run("/v1/wallets", "POST", { currency })
                    }
                >
                    Create wallet
                </button>
                <p className="notice">
                    Demo funding happens in your terminal, for a fresh unused
                    wallet only.
                </p>
                <code>
                    .venv/bin/python -m app.cli seed --wallet{" "}
                    {wallet?.id ?? "WALLET_ID"} --amount 1000
                </code>
            </Panel>
            <Panel title="Inspect balance">
                <Field
                    label="Wallet ID"
                    value={id}
                    onChange={(e) => setId(e.target.value)}
                />
                <button
                    disabled={!id || task.busy}
                    onClick={() =>
                        void task.run("/v1/wallets/" + encodeURIComponent(id))
                    }
                >
                    Load wallet
                </button>
                {wallet?.balance !== undefined && (
                    <p className="metric">
                        {formatAmount(
                            wallet.balance,
                            wallet.currency ?? currency,
                        )}
                    </p>
                )}
                <Result task={task} />
            </Panel>
        </div>
    );
}
