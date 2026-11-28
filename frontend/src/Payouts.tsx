import { useState } from "react";
import { parseAmount } from "./money";
import { Field, Panel, Result, useTask } from "./ui";

export function Payouts() {
    const task = useTask();
    const [account, setAccount] = useState("");
    const [amount, setAmount] = useState("");
    const [currency, setCurrency] = useState("INR");
    const [id, setId] = useState("");
    const [error, setError] = useState("");
    const [last, setLast] = useState<{
        key: string;
        body: {
            merchant_account_id: string;
            currency: string;
            amount_minor: number;
        };
    } | null>(null);

    async function post(operation: NonNullable<typeof last>) {
        const result = await task.run(
            "/v1/payouts",
            "POST",
            operation.body,
            operation.key,
        );
        if (result) setId((result as { id: string }).id);
    }

    function request() {
        setError("");
        try {
            const operation = {
                key: "payout_" + crypto.randomUUID(),
                body: {
                    merchant_account_id: account,
                    currency,
                    amount_minor: parseAmount(amount),
                },
            };
            setLast(operation);
            void post(operation);
        } catch (issue) {
            setError((issue as Error).message);
        }
    }

    return (
        <Panel title="Simulated payout settlement">
            <Field
                label="Payout merchant account ID"
                value={account}
                onChange={(e) => setAccount(e.target.value)}
            />
            <Field
                label="Payout amount"
                value={amount}
                onChange={(e) => setAmount(e.target.value)}
            />
            <label>
                Payout currency
                <select
                    value={currency}
                    onChange={(e) => setCurrency(e.target.value)}
                >
                    <option>INR</option>
                    <option>USD</option>
                </select>
            </label>
            <div className="actions">
                <button
                    disabled={!account || !amount || task.busy}
                    onClick={request}
                >
                    Request payout
                </button>
                <button
                    disabled={!last || task.busy}
                    onClick={() => {
                        if (last) void post(last);
                    }}
                >
                    Retry last payout
                </button>
            </div>
            <Field
                label="Payout ID"
                value={id}
                onChange={(e) => setId(e.target.value)}
            />
            <button
                disabled={!id || task.busy}
                onClick={() =>
                    void task.run("/v1/payouts/" + encodeURIComponent(id))
                }
            >
                Inspect payout
            </button>
            {error && (
                <p role="alert" className="error">
                    {error}
                </p>
            )}
            <Result task={task} />
        </Panel>
    );
}
