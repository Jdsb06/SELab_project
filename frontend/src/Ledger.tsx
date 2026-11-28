import { useState } from "react";
import { Field, Panel, Result, useTask } from "./ui";
export function Ledger() {
    const task = useTask();
    const history = useTask();
    const [id, setId] = useState("");
    const [wallet, setWallet] = useState("");
    const [cursor, setCursor] = useState("");
    const [confirm, setConfirm] = useState(false);
    const data = task.data as {
        id?: string;
        reversal_of?: string;
        reversed_by?: string;
    } | null;
    return (
        <div className="grid">
            <Panel title="Immutable transaction">
                <Field
                    label="Transaction ID"
                    value={id}
                    onChange={(e) => {
                        setId(e.target.value);
                        setConfirm(false);
                    }}
                />
                <button
                    disabled={!id || task.busy}
                    onClick={() =>
                        void task.run(
                            "/v1/transactions/" + encodeURIComponent(id),
                        )
                    }
                >
                    Inspect transaction
                </button>
                {data?.id && (
                    <>
                        <div className="actions">
                            <button onClick={() => setConfirm(true)}>
                                Reverse
                            </button>
                            {[data.reversal_of, data.reversed_by]
                                .filter(Boolean)
                                .map((link) => (
                                    <button
                                        key={link}
                                        onClick={() => {
                                            setId(link!);
                                            void task.run(
                                                "/v1/transactions/" +
                                                    encodeURIComponent(link!),
                                            );
                                        }}
                                    >
                                        Inspect linked {link}
                                    </button>
                                ))}
                        </div>
                        {confirm && (
                            <div role="group" aria-label="Confirm reversal">
                                <p>
                                    This appends a compensating transaction.
                                    Current funds and prior reversal are checked
                                    by the API.
                                </p>
                                <button
                                    onClick={() => {
                                        setConfirm(false);
                                        void task.run(
                                            "/v1/transactions/" +
                                                encodeURIComponent(data.id!) +
                                                "/reversal",
                                            "POST",
                                            undefined,
                                            "rev_" + crypto.randomUUID(),
                                        );
                                    }}
                                >
                                    Confirm reversal
                                </button>
                                <button onClick={() => setConfirm(false)}>
                                    Keep original
                                </button>
                            </div>
                        )}
                    </>
                )}
                <Result task={task} />
            </Panel>
            <Panel title="Wallet history">
                <Field
                    label="History wallet ID"
                    value={wallet}
                    onChange={(e) => setWallet(e.target.value)}
                />
                <Field
                    label="Page cursor"
                    value={cursor}
                    onChange={(e) => setCursor(e.target.value)}
                />
                <button
                    disabled={!wallet || history.busy}
                    onClick={() =>
                        void history.run(
                            "/v1/wallets/" +
                                encodeURIComponent(wallet) +
                                "/transactions?limit=20" +
                                (cursor
                                    ? "&cursor=" + encodeURIComponent(cursor)
                                    : ""),
                        )
                    }
                >
                    Load history
                </button>
                <Result task={history} />
                {!!history.data && (
                    <button
                        onClick={() => {
                            const next = (
                                history.data as { next_cursor?: string }
                            ).next_cursor;
                            if (next) {
                                setCursor(next);
                                void history.run(
                                    "/v1/wallets/" +
                                        encodeURIComponent(wallet) +
                                        "/transactions?limit=20&cursor=" +
                                        encodeURIComponent(next),
                                );
                            }
                        }}
                    >
                        Next page
                    </button>
                )}
                <p className="notice">
                    History pagination depends on EXT-7. Statements and running
                    balances are unavailable until a documented statement API is
                    implemented. A failed history request is not an empty
                    statement.
                </p>
            </Panel>
        </div>
    );
}
