import { createContext, useContext, useState, type ReactNode } from "react";
import { api, ApiError, type Keys } from "./api";
export const Session = createContext<{
    keys: Keys;
    offline: (value: boolean) => void;
}>({ keys: { admin: "", merchant: "" }, offline: () => {} });
export function useTask() {
    const { keys, offline } = useContext(Session);
    const [data, setData] = useState<unknown>(null);
    const [error, setError] = useState("");
    const [busy, setBusy] = useState(false);
    async function run(
        path: string,
        method = "GET",
        body?: object,
        key?: string,
    ) {
        setBusy(true);
        setData(null);
        setError("");
        try {
            const result = await api(path, keys, method, body, key);
            setData(result);
            offline(false);
            return result;
        } catch (e) {
            const issue = e as ApiError;
            offline(issue.status === 0);
            setError(
                `${issue.message}${issue.retryAfter ? ` Retry after ${issue.retryAfter} seconds; keep the same key.` : ""}${issue.requestId ? ` · ${issue.requestId}` : ""}`,
            );
            return null;
        } finally {
            setBusy(false);
        }
    }
    return { data, error, busy, run };
}
export function Field({
    label,
    ...props
}: { label: string } & React.InputHTMLAttributes<HTMLInputElement>) {
    return (
        <label>
            {label}
            <input {...props} />
        </label>
    );
}
export function Result({ task }: { task: ReturnType<typeof useTask> }) {
    return (
        <div aria-live="polite">
            {task.busy && <p>Loading…</p>}
            {task.error && (
                <p role="alert" className="error">
                    {task.error}
                </p>
            )}
            {task.data !== null && (
                <pre tabIndex={0}>{JSON.stringify(task.data, null, 2)}</pre>
            )}
        </div>
    );
}
export function Panel({
    title,
    children,
}: {
    title: string;
    children: ReactNode;
}) {
    return (
        <section className="panel">
            <h2>{title}</h2>
            {children}
        </section>
    );
}
