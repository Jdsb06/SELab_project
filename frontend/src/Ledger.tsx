import { useState } from "react";
import { AccountStatement } from "./AccountStatement";
import { Field, Panel, Result, useTask } from "./ui";
export function Ledger() {
    const task = useTask();
    const [id, setId] = useState("");
    const [confirm, setConfirm] = useState(false);
    const data = task.data as {
        id: string;
        type: string;
        reversal_of?: string;
        reversed_by?: string;
    } | null;
    return (
        <div className="grid">
            <Panel title="Immutable transaction">
                <Field
                    label="Transaction ID"
                    disabled={task.busy}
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
                {data?.id === id && (
                    <>
                        <div className="actions">
                            {(data.type === "TRANSFER" ||
                                data.type === "SEED") && (
                                <button onClick={() => setConfirm(true)}>
                                    Reverse
                                </button>
                            )}
                            {[data.reversal_of, data.reversed_by]
                                .filter(Boolean)
                                .map((link) => (
                                    <button
                                        key={link}
                                        onClick={() => {
                                            setId(link!);
                                            setConfirm(false);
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
                                        void task
                                            .run(
                                                "/v1/transactions/" +
                                                    encodeURIComponent(
                                                        data.id,
                                                    ) +
                                                    "/reversal",
                                                "POST",
                                                undefined,
                                                "rev_" + crypto.randomUUID(),
                                            )
                                            .then((record) => {
                                                if (record)
                                                    setId(
                                                        (
                                                            record as {
                                                                id: string;
                                                            }
                                                        ).id,
                                                    );
                                            });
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
            <AccountStatement />
        </div>
    );
}
