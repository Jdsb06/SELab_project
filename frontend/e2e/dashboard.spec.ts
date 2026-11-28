import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
test("core pages are accessible and create real wallets", async ({ page }) => {
    await page.goto("/app");
    await expect(
        page.getByRole("heading", { name: "Wallets", exact: true }),
    ).toBeVisible();
    await page
        .getByRole("button", { name: "Create wallet", exact: true })
        .click();
    await expect(page.locator("pre")).toContainText("wal_");
    for (const name of [
        "Wallets",
        "Transfers",
        "Ledger",
        "Reconciliation",
        "Payments",
        "Payouts",
        "Webhooks",
    ]) {
        await page.getByRole("link", { name, exact: true }).click();
        await expect(
            page.getByRole("heading", { name, exact: true }),
        ).toBeVisible();
        const audit = await new AxeBuilder({ page }).analyze();
        expect(
            audit.violations.filter((v) =>
                ["serious", "critical"].includes(v.impact ?? ""),
            ),
        ).toEqual([]);
        await page.screenshot({
            path: `test-results/${name}-${test.info().project.name}.png`,
            fullPage: true,
        });
    }
});

test("real replay, conflict, concurrent demo, reversal rejection and corrupt reconciliation", async ({
    page,
    request,
}) => {
    const source = (
        await (
            await request.post("/v1/wallets", { data: { currency: "INR" } })
        ).json()
    ).id;
    const destination = (
        await (
            await request.post("/v1/wallets", { data: { currency: "INR" } })
        ).json()
    ).id;
    await request.post("/_fixture/seed", {
        data: { wallet: source, amount: 1000 },
    });
    await page.goto("/app#Transfers");
    await page.getByLabel("Source wallet", { exact: true }).fill(source);
    await page
        .getByLabel("Destination wallet", { exact: true })
        .fill(destination);
    await page.getByLabel("Amount", { exact: true }).fill("2");
    await page.getByRole("button", { name: "Transfer", exact: true }).click();
    await expect(page.locator("pre")).toContainText("txn_");
    const first = await page.locator("pre").textContent();
    const id = JSON.parse(first!).id;
    await page
        .getByRole("button", { name: "Retry with same key", exact: true })
        .click();
    await expect(page.locator("pre")).toHaveText(first!);
    await page
        .getByRole("button", {
            name: "Reuse key with changed amount",
            exact: true,
        })
        .click();
    await expect(page.getByRole("alert")).toContainText("Key already used");
    await page.getByLabel("Amount", { exact: true }).fill("3");
    await page.getByRole("button", { name: "Transfer", exact: true }).click();
    await expect(page.locator("pre")).toContainText("txn_");
    await page
        .getByRole("button", {
            name: "Fire 2 concurrent transfers",
            exact: true,
        })
        .click();
    await expect(page.getByText(/Committed ·/)).toHaveCount(1);
    await expect(page.getByText(/Rejected ·/)).toHaveCount(1);
    await page.goto("/app#Ledger");
    await page.getByLabel("Transaction ID", { exact: true }).fill(id);
    await page
        .getByRole("button", { name: "Inspect transaction", exact: true })
        .click();
    await page.getByRole("button", { name: "Reverse", exact: true }).click();
    await page
        .getByRole("button", { name: "Confirm reversal", exact: true })
        .click();
    await expect(page.locator("pre")).toContainText("REVERSAL");
    await page.getByLabel("Transaction ID", { exact: true }).fill(id);
    await page
        .getByRole("button", { name: "Inspect transaction", exact: true })
        .click();
    await expect(page.locator("pre")).toContainText("TRANSFER");
    await page.getByRole("button", { name: "Reverse", exact: true }).click();
    await page
        .getByRole("button", { name: "Confirm reversal", exact: true })
        .click();
    await expect(page.getByRole("alert")).toContainText("already reversed");
    await request.post("/_fixture/corrupt");
    await page.goto("/app#Reconciliation");
    await page.getByText("Credentials", { exact: true }).click();
    await page
        .getByLabel("Admin key", { exact: true })
        .fill("test-only-dashboard-admin");
    await page
        .getByRole("button", { name: "Run reconciliation", exact: true })
        .click();
    await expect(page.getByText("FAIL · discrepancies found")).toBeVisible();
    await expect(page.getByText("PASS · ledger reconciles")).toHaveCount(0);
});

test("401, Retry-After and server failures never appear as pass", async ({
    page,
}) => {
    await page.goto("/app#Reconciliation");
    await page
        .getByRole("button", { name: "Run reconciliation", exact: true })
        .click();
    await expect(page.getByRole("alert")).toBeVisible();
    for (const status of [429, 500]) {
        await page.route("**/v1/admin/reconciliation", (route) =>
            route.fulfill({
                status,
                contentType: "application/problem+json",
                headers: status === 429 ? { "Retry-After": "2" } : {},
                body: JSON.stringify({
                    detail: status === 429 ? "Slow down" : "Scan failed",
                    request_id: "req_fixture",
                }),
            }),
        );
        await page
            .getByRole("button", { name: "Run reconciliation", exact: true })
            .click();
        await expect(page.getByRole("alert")).toContainText(
            status === 429 ? "Retry after 2" : "Scan failed",
        );
        await expect(page.getByText("PASS · ledger reconciles")).toHaveCount(0);
        await page.unroute("**/v1/admin/reconciliation");
    }
});
