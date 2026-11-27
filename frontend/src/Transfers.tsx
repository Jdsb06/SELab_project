import { useState } from "react";
import { api, type TransferBody } from "./api";
import { useContext } from "react";
import { Session, Field, Panel, Result, useTask } from "./ui";
import { parseAmount } from "./money";
export function Transfers() {
    const task = useTask();
    const { keys } = useContext(Session);
    const [source, setSource] = useState("");
    const [destination, setDestination] = useState("");
    const [amount, setAmount] = useState("");
    const [currency, setCurrency] = useState("INR");
    const [submitted, setSubmitted] = useState<{
        body: TransferBody;
        key: string;
    } | null>(null);
    const [note, setNote] = useState("");
    const [race, setRace] = useState<string[]>([]);
    async function submit() {
        try {
            const body: TransferBody = {
                source_account_id: source,
                destination_account_id: destination,
                amount_minor: parseAmount(amount),
                currency: currency as "INR" | "USD",
            };
            const key = "demo_" + crypto.randomUUID();
            setSubmitted({ body, key });
            setNote("");
            await task.run("/v1/transfers", "POST", body, key);
        } catch (e) {
            setNote((e as Error).message);
        }
    }
    async function concurrent() {
        if (!submitted) return;
        setRace(
            await Promise.all(
                [1, 2].map(async () => {
                    try {
                        const data = await api(
                            "/v1/transfers",
                            keys,
                            "POST",
                            submitted.body,
                            "race_" + crypto.randomUUID(),
                        );
                        return "Committed · " + (data as { id: string }).id;
                    } catch (e) {
                        return "Rejected · " + (e as Error).message;
                    }
                }),
            ),
        );
    }
    return (
        <Panel title="Move money. Prove it moved once.">
            <p>
                Use a source funded by the disposable seed CLI. Amounts below
                are major units, converted exactly to paise/cents.
            </p>
            <div className="grid">
                <Field
                    label="Source wallet"
                    value={source}
                    onChange={(e) => setSource(e.target.value)}
                />
                <Field
                    label="Destination wallet"
                    value={destination}
                    onChange={(e) => setDestination(e.target.value)}
                />
                <Field
                    label="Amount"
                    inputMode="decimal"
                    value={amount}
                    onChange={(e) => setAmount(e.target.value)}
                />
                <label>
                    Transfer currency
                    <select
                        value={currency}
                        onChange={(e) => setCurrency(e.target.value)}
                    >
                        <option>INR</option>
                        <option>USD</option>
                    </select>
                </label>
            </div>
            <button
                className="primary"
                disabled={task.busy}
                onClick={() => void submit()}
            >
                Transfer
            </button>
            {note && (
                <p role="alert" className="error">
                    {note}
                </p>
            )}
            {submitted && (
                <>
                    <p>
                        Idempotency-Key: <code>{submitted.key}</code>
                    </p>
                    <div className="actions">
                        <button
                            disabled={task.busy}
                            onClick={() => {
                                setNote(
                                    "Replay requested with the original payload and key. Compare the transaction ID; no second debit.",
                                );
                                void task.run(
                                    "/v1/transfers",
                                    "POST",
                                    submitted.body,
                                    submitted.key,
                                );
                            }}
                        >
                            Retry with same key
                        </button>
                        <button
                            disabled={task.busy}
                            onClick={() => {
                                setNote("");
                                if (
                                    submitted.body.amount_minor ===
                                    Number.MAX_SAFE_INTEGER
                                ) {
                                    setNote(
                                        "Cannot increase amount beyond the safe browser limit.",
                                    );
                                    return;
                                }
                                void task.run(
                                    "/v1/transfers",
                                    "POST",
                                    {
                                        ...submitted.body,
                                        amount_minor:
                                            submitted.body.amount_minor + 1,
                                    },
                                    submitted.key,
                                );
                            }}
                        >
                            Reuse key with changed amount
                        </button>
                        <button onClick={() => void concurrent()}>
                            Fire 2 concurrent transfers
                        </button>
                    </div>
                    <p className="notice">
                        For exactly one success, use a fresh funded source whose
                        available balance covers one transfer but not two. These
                        are real operations with independent keys.
                    </p>
                </>
            )}
            {race.map((item, i) => (
                <p key={i}>{item}</p>
            ))}
            <Result task={task} />
        </Panel>
    );
}
