import {
    render,
    screen,
    fireEvent,
    waitFor,
    act,
} from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { Wallets } from "./Wallets";
import { Transfers } from "./Transfers";
import { Ledger } from "./Ledger";
import { Payouts } from "./Payouts";
import { WebhookDeliveries } from "./WebhookDeliveries";
import { Payments, Reconciliation } from "./Panels";
import App from "./App";
const change = (label: string, value: string) =>
    fireEvent.change(screen.getByLabelText(label), { target: { value } });
const click = (name: string) =>
    fireEvent.click(screen.getByRole("button", { name }));
let request: ReturnType<typeof vi.fn>;
beforeEach(() => {
    location.hash = "";
    request = vi.fn(
        async () =>
            new Response(
                JSON.stringify({
                    id: "wal_test",
                    balance: 100,
                    currency: "INR",
                }),
            ),
    );
    vi.stubGlobal("fetch", request);
});
afterEach(() => vi.unstubAllGlobals());
test("wallet create and inspect exact balance and seed hint", async () => {
    render(<Wallets />);
    change("Currency", "USD");
    click("Create wallet");
    await screen.findByText("INR 1.00");
    expect(screen.getByText(/app.cli seed/)).toHaveTextContent("wal_test");
    change("Wallet ID", "wal_test");
    click("Load wallet");
    await waitFor(() => expect(request).toHaveBeenCalledTimes(2));
});
test("transfer replay immutable request and changed amount and race", async () => {
    render(<Transfers />);
    change("Source wallet", "wal_source");
    change("Destination wallet", "wal_dest");
    change("Transfer currency", "USD");
    change("Amount", "2.50");
    click("Transfer");
    await screen.findByText(/Idempotency-Key:/);
    await waitFor(() =>
        expect(screen.queryByText("Loading…")).not.toBeInTheDocument(),
    );
    const first = request.mock.calls[0][1];
    click("Retry with same key");
    await waitFor(() => expect(request).toHaveBeenCalledTimes(2));
    expect(request.mock.calls[1][1].body).toBe(first.body);
    expect(request.mock.calls[1][1].headers["Idempotency-Key"]).toBe(
        first.headers["Idempotency-Key"],
    );
    await waitFor(() =>
        expect(screen.queryByText("Loading…")).not.toBeInTheDocument(),
    );
    click("Reuse key with changed amount");
    await waitFor(() => expect(request).toHaveBeenCalledTimes(3));
    expect(JSON.parse(request.mock.calls[2][1].body).amount_minor).toBe(251);
    await waitFor(() =>
        expect(screen.queryByText("Loading…")).not.toBeInTheDocument(),
    );
    request.mockRejectedValueOnce(Error("offline"));
    click("Fire 2 concurrent transfers");
    await screen.findByText(/Rejected/);
    await screen.findByText(/Committed/);
    change("Amount", "0");
    click("Transfer");
    await screen.findByRole("alert");
});
test("ledger links reversal confirmation and paginated history", async () => {
    request.mockImplementation(
        async (url: string) =>
            new Response(
                JSON.stringify(
                    url.includes("transactions?")
                        ? {
                              items: [
                                  {
                                      id: "txn_one",
                                      type: "PAYOUT",
                                      created_at: "2026-11-28",
                                      delta_minor: -25,
                                      balance_minor: 75,
                                  },
                              ],
                              currency: "INR",
                              next_cursor: url.includes("cursor=")
                                  ? null
                                  : "next",
                          }
                        : {
                              id: "txn_one",
                              type: "TRANSFER",
                              reversal_of: "txn_old",
                              reversed_by: "txn_new",
                          },
                ),
            ),
    );
    render(<Ledger />);
    change("Transaction ID", "txn_one");
    click("Inspect transaction");
    await screen.findByRole("button", { name: "Reverse" });
    change("Transaction ID", "txn_other");
    expect(
        screen.queryByRole("button", { name: "Reverse" }),
    ).not.toBeInTheDocument();
    change("Transaction ID", "txn_one");
    click("Reverse");
    click("Keep original");
    click("Reverse");
    click("Confirm reversal");
    await waitFor(() => expect(request).toHaveBeenCalledTimes(2));
    await screen.findByRole("button", { name: /Inspect linked txn_old/ });
    click("Inspect linked txn_old");
    await waitFor(() => expect(request).toHaveBeenCalledTimes(3));
    change("History wallet ID", "wal_one");
    click("Load history");
    await screen.findByRole("button", { name: "Next page" });
    expect(screen.getByText("INR 0.75")).toBeInTheDocument();
    click("Next page");
    await waitFor(() => expect(request).toHaveBeenCalledTimes(5));
});
test("reconciliation errors replace prior pass and failures stay failures", async () => {
    request.mockResolvedValueOnce(
        new Response(
            JSON.stringify({
                status: "ok",
                debit_totals: { INR: 100 },
                credit_totals: { INR: 100 },
                mismatches: [],
            }),
        ),
    );
    render(<Reconciliation />);
    click("Run reconciliation");
    await screen.findByText("PASS · ledger reconciles");
    request.mockResolvedValueOnce(
        new Response(JSON.stringify({ detail: "Scan failed" }), {
            status: 500,
        }),
    );
    click("Run reconciliation");
    await screen.findByRole("alert");
    expect(
        screen.queryByText("PASS · ledger reconciles"),
    ).not.toBeInTheDocument();
    request.mockResolvedValueOnce(
        new Response(
            JSON.stringify({
                status: "mismatch",
                debit_totals: { INR: 100 },
                credit_totals: {},
                mismatches: [{ code: "drift" }],
            }),
        ),
    );
    click("Run reconciliation");
    await screen.findByText("FAIL · discrepancies found");
    expect(
        screen.getByRole("table", { name: "Discrepancies" }),
    ).toBeInTheDocument();
});
test("payment lifecycle and balance use actual operation endpoints", async () => {
    request.mockResolvedValue(
        new Response(JSON.stringify({ id: "pi_one", status: "CREATED" })),
    );
    render(<Payments />);
    change("Merchant account ID", "mac_one");
    change("Payer wallet ID", "wal_one");
    change("Payment intent ID", "pi_one");
    change("Payment currency", "USD");
    change("Payment or refund amount", "6");
    for (const name of [
        "Create",
        "Inspect",
        "Confirm",
        "Capture",
        "Cancel",
        "Refund",
    ]) {
        request.mockImplementation(
            async () =>
                new Response(
                    JSON.stringify({ id: "pi_one", status: "CREATED" }),
                ),
        );
        click(name);
        await waitFor(() =>
            expect(screen.queryByText("Loading…")).not.toBeInTheDocument(),
        );
    }
    change("Merchant ID", "mer_one");
    click("Load merchant");
    await waitFor(() => expect(request).toHaveBeenCalledTimes(7));
    change("Payment or refund amount", "bad");
    click("Refund");
    await screen.findByRole("alert");
});
test("payout can be retried with the same payload and inspected", async () => {
    request.mockImplementation(
        async () =>
            new Response(
                JSON.stringify({ id: "txn_payout", status: "SETTLED" }),
            ),
    );
    render(<Payouts />);
    change("Payout merchant account ID", "mac_one");
    change("Payout amount", "bad");
    click("Request payout");
    await screen.findByRole("alert");
    change("Payout amount", "2.00");
    click("Request payout");
    await waitFor(() =>
        expect(screen.getByLabelText("Payout ID")).toHaveValue("txn_payout"),
    );
    change("Payout amount", "3.00");
    click("Retry last payout");
    await waitFor(() => expect(request).toHaveBeenCalledTimes(2));
    const first = request.mock.calls[0][1];
    const retry = request.mock.calls[1][1];
    expect(retry.body).toEqual(first.body);
    expect(retry.headers["Idempotency-Key"]).toEqual(
        first.headers["Idempotency-Key"],
    );
    click("Inspect payout");
    await waitFor(() => expect(request).toHaveBeenCalledTimes(3));
    expect(request.mock.calls[2][0]).toBe("/v1/payouts/txn_payout");
});

test("webhook list, inspection and keyed replay use the same delivery", async () => {
    request.mockImplementation(
        async (url: string) =>
            new Response(
                JSON.stringify(
                    url === "/v1/webhook-deliveries"
                        ? [
                              {
                                  id: "delivery_one",
                                  event_id: "evt_one",
                                  status: "DEAD",
                                  attempts: 6,
                              },
                          ]
                        : { id: "delivery_one", status: "PENDING" },
                ),
            ),
    );
    render(<WebhookDeliveries />);
    expect(
        screen.getByRole("button", { name: "Replay delivery" }),
    ).toBeDisabled();
    click("Load deliveries");
    await screen.findByText("DEAD");
    click("delivery_one");
    await waitFor(() =>
        expect(request.mock.calls[1][0]).toBe(
            "/v1/webhook-deliveries/delivery_one",
        ),
    );
    click("Replay delivery");
    await screen.findByRole("button", { name: "Start another replay" });
    click("Replay delivery");
    await waitFor(() => expect(request).toHaveBeenCalledTimes(4));
    expect(request.mock.calls[2][0]).toBe(
        "/v1/webhook-deliveries/delivery_one/replay",
    );
    expect(request.mock.calls[3][1].headers["Idempotency-Key"]).toBe(
        request.mock.calls[2][1].headers["Idempotency-Key"],
    );
    click("Start another replay");
    change("Delivery ID", "delivery_two");
    click("Inspect delivery");
    await waitFor(() =>
        expect(request.mock.calls[4][0]).toBe(
            "/v1/webhook-deliveries/delivery_two",
        ),
    );
});
test("skip link focuses the current page without changing navigation", async () => {
    request.mockImplementation(async () => new Response('{"status":"ok"}'));
    location.hash = "#Ledger";
    render(<App />);
    fireEvent.click(screen.getByRole("link", { name: "Skip to content" }));
    expect(screen.getByRole("main")).toHaveFocus();
    expect(location.hash).toBe("#Ledger");
    expect(
        screen.getByRole("heading", { name: /^Ledger$/ }),
    ).toBeInTheDocument();
    await waitFor(() => expect(request).toHaveBeenCalled());
    location.hash = "";
});
test("all routes and network banner remain accessible", async () => {
    request.mockRejectedValue(Error("offline"));
    render(<App />);
    await screen.findByText(/Backend unreachable. Start/);
    for (const name of [
        "Transfers",
        "Ledger",
        "Reconciliation",
        "Payments",
        "Payouts",
        "Webhooks",
        "Wallets",
    ]) {
        await act(async () => {
            location.hash = name;
            dispatchEvent(new Event("hashchange"));
        });
        expect(screen.getByRole("heading", { name })).toBeInTheDocument();
    }
    fireEvent.click(screen.getByText("Credentials"));
    change("Merchant API key", "test-only");
    click("Clear keys");
});
