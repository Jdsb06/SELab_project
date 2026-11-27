import { useState } from "react";
import { Field, Panel, Result, useTask } from "./ui";
import { parseAmount, formatAmount } from "./money";
export function Reconciliation() {
    const task = useTask();
    const report =
        task.error || task.busy
            ? null
            : (task.data as {
                  status: string;
                  debit_totals: Record<string, string>;
                  credit_totals: Record<string, string>;
                  mismatches: {
                      code?: string;
                      wallet_id?: string;
                      txn_id?: string;
                      currency?: string;
                      expected_minor?: string;
                      actual_minor?: string;
                  }[];
              } | null);
    return (
        <Panel title="Reconcile the committed ledger">
            <p>
                A consistent snapshot of debits, credits and recorded balances.
                Requires your admin key.
            </p>
            <button
                className="primary"
                disabled={task.busy}
                onClick={() => void task.run("/v1/admin/reconciliation")}
            >
                Run reconciliation
            </button>
            {report && (
                <>
                    <h3 className={report.status === "ok" ? "notice" : "error"}>
                        {report.status === "ok"
                            ? "PASS · ledger reconciles"
                            : "FAIL · discrepancies found"}
                    </h3>
                    <table>
                        <caption>Totals by currency</caption>
                        <thead>
                            <tr>
                                <th>Currency</th>
                                <th>Debits</th>
                                <th>Credits</th>
                            </tr>
                        </thead>
                        <tbody>
                            {Object.keys(report.debit_totals ?? {}).map(
                                (currency) => (
                                    <tr key={currency}>
                                        <td>{currency}</td>
                                        <td>
                                            {formatAmount(
                                                report.debit_totals[currency],
                                                currency,
                                            )}
                                        </td>
                                        <td>
                                            {formatAmount(
                                                report.credit_totals[
                                                    currency
                                                ] ?? "0",
                                                currency,
                                            )}
                                        </td>
                                    </tr>
                                ),
                            )}
                        </tbody>
                    </table>
                    <p>{report.mismatches.length} discrepancies</p>
                    {report.mismatches.length > 0 && (
                        <table>
                            <caption>Discrepancies</caption>
                            <thead>
                                <tr>
                                    <th>Reason</th>
                                    <th>Affected record</th>
                                    <th>Expected minor units</th>
                                    <th>Actual minor units</th>
                                </tr>
                            </thead>
                            <tbody>
                                {report.mismatches.map((item, index) => (
                                    <tr key={index}>
                                        <td>{item.code}</td>
                                        <td>{item.wallet_id ?? item.txn_id}</td>
                                        <td>{item.expected_minor}</td>
                                        <td>{item.actual_minor}</td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    )}
                </>
            )}
            <Result task={task} />
        </Panel>
    );
}
export function Payments() {
    const task = useTask();
    const balance = useTask();
    const [merchant, setMerchant] = useState("");
    const [account, setAccount] = useState("");
    const [payer, setPayer] = useState("");
    const [id, setId] = useState("");
    const [amount, setAmount] = useState("");
    const [currency, setCurrency] = useState("INR");
    const [note, setNote] = useState("");
    const [key, setKey] = useState("");
    async function action(operation: string) {
        const next = "pay_" + crypto.randomUUID();
        setKey(next);
        setNote("");
        try {
            const base = "/v1/payment-intents/" + encodeURIComponent(id);
            if (operation === "create") {
                const result = await task.run(
                    "/v1/payment-intents",
                    "POST",
                    {
                        merchant_account_id: account,
                        currency,
                        amount_minor: parseAmount(amount),
                    },
                    next,
                );
                if (result) setId((result as { id: string }).id);
            } else if (operation === "inspect") await task.run(base);
            else
                await task.run(
                    base + "/" + operation,
                    "POST",
                    operation === "confirm"
                        ? { payer_account_id: payer }
                        : operation === "refunds"
                          ? { amount_minor: parseAmount(amount) }
                          : undefined,
                    next,
                );
        } catch (e) {
            setNote((e as Error).message);
        }
    }
    return (
        <>
            <Panel title="Payment lifecycle">
                <p>
                    Authorize, then capture once. Refunds append history. Fees
                    are retained; gross refunds require sufficient merchant
                    funds.
                </p>
                <div className="grid">
                    <Field
                        label="Merchant account ID"
                        value={account}
                        onChange={(e) => setAccount(e.target.value)}
                    />
                    <Field
                        label="Payer wallet ID"
                        value={payer}
                        onChange={(e) => setPayer(e.target.value)}
                    />
                    <Field
                        label="Payment intent ID"
                        value={id}
                        onChange={(e) => setId(e.target.value)}
                    />
                    <Field
                        label="Payment or refund amount"
                        value={amount}
                        onChange={(e) => setAmount(e.target.value)}
                    />
                    <label>
                        Payment currency
                        <select
                            value={currency}
                            onChange={(e) => setCurrency(e.target.value)}
                        >
                            <option>INR</option>
                            <option>USD</option>
                        </select>
                    </label>
                </div>
                <div className="actions">
                    {[
                        "create",
                        "inspect",
                        "confirm",
                        "capture",
                        "cancel",
                        "refunds",
                    ].map((operation) => (
                        <button
                            key={operation}
                            disabled={task.busy}
                            onClick={() => void action(operation)}
                        >
                            {operation === "refunds"
                                ? "Refund"
                                : operation[0].toUpperCase() +
                                  operation.slice(1)}
                        </button>
                    ))}
                </div>
                {key && (
                    <p>
                        Request key: <code>{key}</code>
                    </p>
                )}
                {note && (
                    <p role="alert" className="error">
                        {note}
                    </p>
                )}
                {!!task.data && "status" in (task.data as object) && (
                    <p className="tag">
                        {String((task.data as { status: string }).status)}
                    </p>
                )}
                <Result task={task} />
            </Panel>
            <Panel title="Merchant balance">
                <Field
                    label="Merchant ID"
                    value={merchant}
                    onChange={(e) => setMerchant(e.target.value)}
                />
                <button
                    disabled={!merchant || balance.busy}
                    onClick={() =>
                        void balance.run(
                            "/v1/merchants/" + encodeURIComponent(merchant),
                        )
                    }
                >
                    Load merchant
                </button>
                <Result task={balance} />
            </Panel>
        </>
    );
}
export function Unavailable({ page }: { page: string }) {
    return (
        <Panel
            title={
                page === "Payouts"
                    ? "Payout settlement"
                    : "Webhook delivery log"
            }
        >
            <p className="notice">
                Backend capability unavailable.{" "}
                {page === "Payouts"
                    ? "Payout settlement requires the EXT-5 backend."
                    : "Delivery inspection and replay require documented EXT-6 endpoints."}{" "}
                This panel cannot report a completed operation until those APIs
                exist.
            </p>
            <button disabled>
                {page === "Payouts" ? "Request payout" : "Replay delivery"}
            </button>
        </Panel>
    );
}
