import { parse } from "lossless-json";
import type { components } from "./generated";
export type TransferBody = components["schemas"]["TransferCreate"];
export type Keys = { admin: string; merchant: string };
export class ApiError extends Error {
    constructor(
        public status: number,
        message: string,
        public requestId: string,
        public retryAfter: string | null,
    ) {
        super(message);
    }
}
export async function api(
    path: string,
    keys: Keys,
    method = "GET",
    body?: object,
    key?: string,
): Promise<unknown> {
    let response: Response;
    try {
        response = await fetch(path, {
            method,
            headers: {
                "Content-Type": "application/json",
                "X-Request-ID": `req_${crypto.randomUUID()}`,
                ...(keys.admin ? { "X-Admin-Key": keys.admin } : {}),
                ...(keys.merchant ? { "X-API-Key": keys.merchant } : {}),
                ...(key ? { "Idempotency-Key": key } : {}),
            },
            ...(body ? { body: JSON.stringify(body) } : {}),
        });
    } catch {
        throw new ApiError(
            0,
            "Backend unreachable. Check the API server and try again.",
            "",
            null,
        );
    }
    const text = await response.text();
    let data: unknown;
    try {
        data = text ? parse(text, undefined, (number) => number) : null;
    } catch {
        throw new ApiError(
            response.status,
            "The server returned an unreadable response.",
            response.headers.get("X-Request-ID") ?? "",
            null,
        );
    }
    if (!response.ok) {
        const problem = data as {
            detail?: string;
            title?: string;
            request_id?: string;
        };
        throw new ApiError(
            response.status,
            problem?.detail ??
                problem?.title ??
                `Request failed (${response.status})`,
            problem?.request_id ?? "",
            response.headers.get("Retry-After"),
        );
    }
    return data;
}
