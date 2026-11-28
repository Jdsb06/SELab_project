import { useState } from "react";
import type { components } from "./generated";
import { formatAmount } from "./money";
import { Field, Panel, Result, useTask } from "./ui";

type Statement = Omit<components["schemas"]["Statement"], "items"> & {
    items: (Omit<
        components["schemas"]["StatementItem"],
        "delta_minor" | "balance_minor"
    > & {
        delta_minor: string;
        balance_minor: string;
    })[];
};

export function AccountStatement() {
    const task = useTask();
    const [merchant, setMerchant] = useState(false);
    const [account, setAccount] = useState("");
    const [start, setStart] = useState("");
    const [end, setEnd] = useState("");
    const [kind, setKind] = useState("");
    const [last, setLast] = useState("");
    const path = merchant
        ? "/v1/merchant-accounts/" + encodeURIComponent(account) + "/statement"
        : "/v1/wallets/" + encodeURIComponent(account) + "/transactions";
    const params = new URLSearchParams({ limit: "20" });
    if (start) params.set("from_date", start);
    if (end) params.set("through_date", end);
    if (kind) params.set("kind", kind);
    const query = path + "?" + params.toString();
    const statement = last === query ? (task.data as Statement | null) : null;
    const next = statement?.next_cursor;

    return (
        <Panel title="Account history and statements">
            <label>
                Account type
                <select
                    value={merchant ? "merchant" : "wallet"}
                    onChange={(event) =>
                        setMerchant(event.target.value === "merchant")
                    }
                >
                    <option value="wallet">Wallet (admin key)</option>
                    <option value="merchant">Merchant (merchant key)</option>
                </select>
            </label>
            <Field
                label={
                    merchant
                        ? "Statement merchant account ID"
                        : "History wallet ID"
                }
                value={account}
                onChange={(event) => setAccount(event.target.value)}
            />
            <div className="grid">
                <Field
                    label="From date (UTC)"
                    type="date"
                    value={start}
                    onChange={(event) => setStart(event.target.value)}
                />
                <Field
                    label="Through date (UTC)"
                    type="date"
                    value={end}
                    onChange={(event) => setEnd(event.target.value)}
                />
                <label>
                    Transaction type
                    <select
                        value={kind}
                        onChange={(event) => setKind(event.target.value)}
                    >
                        <option value="">All</option>
                        {[
                            "TRANSFER",
                            "SEED",
                            "REVERSAL",
                            "CAPTURE",
                            "REFUND",
                            "PAYOUT",
                            "FEE",
                        ].map((type) => (
                            <option key={type}>{type}</option>
                        ))}
                    </select>
                </label>
            </div>
            <div className="actions">
                <button
                    disabled={!account || task.busy}
                    onClick={() => {
                        setLast(query);
                        void task.run(query);
                    }}
                >
                    Load history
                </button>
                {next && (
                    <button
                        disabled={task.busy}
                        onClick={() =>
                            void task.run(
                                query + "&cursor=" + encodeURIComponent(next),
                            )
                        }
                    >
                        Next page
                    </button>
                )}
            </div>
            {statement &&
                (statement.items.length ? (
                    <table>
                        <caption>Committed postings</caption>
                        <thead>
                            <tr>
                                <th>Transaction</th>
                                <th>Type</th>
                                <th>Booked at</th>
                                <th>Change</th>
                                <th>Running balance</th>
                            </tr>
                        </thead>
                        <tbody>
                            {statement.items.map((row) => (
                                <tr key={row.id}>
                                    <td>{row.id}</td>
                                    <td>{row.type}</td>
                                    <td>{row.created_at}</td>
                                    <td>
                                        {formatAmount(
                                            row.delta_minor,
                                            statement.currency,
                                        )}
                                    </td>
                                    <td>
                                        {formatAmount(
                                            row.balance_minor,
                                            statement.currency,
                                        )}
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                ) : (
                    <p>No transactions in this range.</p>
                ))}
            {last === query && (task.error || task.busy) && (
                <Result task={task} />
            )}
        </Panel>
    );
}
