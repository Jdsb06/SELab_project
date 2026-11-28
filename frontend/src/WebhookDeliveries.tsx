import { useState } from "react";
import type { components } from "./generated";
import { Field, Panel, Result, useTask } from "./ui";

type Delivery = components["schemas"]["DeliveryView"];

export function WebhookDeliveries() {
    const list = useTask();
    const detail = useTask();
    const [id, setId] = useState("");
    const [lastReplay, setLastReplay] = useState<{
        id: string;
        key: string;
    } | null>(null);
    const deliveries = list.data as Delivery[] | null;

    function route(deliveryId: string) {
        return "/v1/webhook-deliveries/" + encodeURIComponent(deliveryId);
    }

    function inspect(deliveryId: string) {
        setId(deliveryId);
        void detail.run(route(deliveryId));
    }

    function replay() {
        if (!lastReplay || lastReplay.id !== id) {
            const key = "delivery_" + crypto.randomUUID();
            setLastReplay({ id, key });
            void detail.run(route(id) + "/replay", "POST", undefined, key);
        } else {
            void detail.run(
                route(id) + "/replay",
                "POST",
                undefined,
                lastReplay.key,
            );
        }
    }

    return (
        <Panel title="Webhook delivery log">
            <button
                disabled={list.busy}
                onClick={() => void list.run("/v1/webhook-deliveries")}
            >
                Load deliveries
            </button>
            {deliveries &&
                (deliveries.length ? (
                    <table>
                        <caption>Recent delivery status</caption>
                        <thead>
                            <tr>
                                <th>Delivery</th>
                                <th>Event</th>
                                <th>Status</th>
                                <th>Attempts</th>
                            </tr>
                        </thead>
                        <tbody>
                            {deliveries.map((delivery) => (
                                <tr key={delivery.id}>
                                    <td>
                                        <button
                                            disabled={detail.busy}
                                            onClick={() => inspect(delivery.id)}
                                        >
                                            {delivery.id}
                                        </button>
                                    </td>
                                    <td>{delivery.event_id}</td>
                                    <td>{delivery.status}</td>
                                    <td>{delivery.attempts}</td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                ) : (
                    <p>No deliveries recorded.</p>
                ))}
            {(list.error || list.busy) && <Result task={list} />}
            <Field
                label="Delivery ID"
                value={id}
                disabled={detail.busy}
                onChange={(event) => {
                    setId(event.target.value);
                    setLastReplay(null);
                }}
            />
            <div className="actions">
                <button
                    disabled={!id || detail.busy}
                    onClick={() => inspect(id)}
                >
                    Inspect delivery
                </button>
                <button disabled={!id || detail.busy} onClick={replay}>
                    Replay delivery
                </button>
                {lastReplay?.id === id && (
                    <button
                        disabled={detail.busy}
                        onClick={() => setLastReplay(null)}
                    >
                        Start another replay
                    </button>
                )}
            </div>
            <Result task={detail} />
        </Panel>
    );
}
