import { afterEach, expect, test, vi } from "vitest";
import { api, ApiError } from "./api";
afterEach(() => vi.unstubAllGlobals());
test("lossless response and request headers", async () => {
    const fetch = vi
        .fn()
        .mockResolvedValue(new Response('{"balance":9007199254740993}'));
    vi.stubGlobal("fetch", fetch);
    expect(await api("/v1/wallets", { admin: "", merchant: "" })).toEqual({
        balance: "9007199254740993",
    });
    expect(fetch.mock.calls[0][1].headers["X-Request-ID"]).toMatch(/^req_/);
});
test("problem and retry after", async () => {
    vi.stubGlobal(
        "fetch",
        vi
            .fn()
            .mockResolvedValue(
                new Response('{"detail":"Slow down","request_id":"req_test"}', {
                    status: 429,
                    headers: { "Retry-After": "2" },
                }),
            ),
    );
    try {
        await api("/v1/wallets", { admin: "", merchant: "" });
        throw Error("expected failure");
    } catch (e) {
        expect(e).toBeInstanceOf(ApiError);
        expect((e as ApiError).retryAfter).toBe("2");
    }
});
test("unreachable and malformed response", async () => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(Error("offline")));
    await expect(api("/health", { admin: "", merchant: "" })).rejects.toThrow(
        "unreachable",
    );
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response("oops")));
    await expect(api("/health", { admin: "", merchant: "" })).rejects.toThrow(
        "unreadable",
    );
});
