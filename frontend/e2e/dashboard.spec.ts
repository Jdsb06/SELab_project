import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
test("dark theme uses readable surfaces without inverting the dashboard", async ({
    page,
}) => {
    await page.goto("/app");
    await page.getByRole("button", { name: "Dark theme" }).click();
    const theme = await page.locator(".layout").evaluate((layout) => {
        const panel = layout.querySelector(".panel");
        return {
            filter: getComputedStyle(layout).filter,
            background: getComputedStyle(layout).backgroundColor,
            panelBackground: panel
                ? getComputedStyle(panel).backgroundColor
                : "",
        };
    });
    expect(theme.filter).toBe("none");
    expect(theme.background).not.toBe("rgba(0, 0, 0, 0)");
    expect(theme.panelBackground).not.toBe("rgb(255, 255, 255)");
});

test("mobile navigation scrolls without widening the page", async ({
    page,
}) => {
    await page.setViewportSize({ width: 360, height: 780 });
    await page.goto("/app");
    const navigation = page.getByRole("navigation", { name: "Dashboard" });
    const dimensions = await navigation.evaluate((element) => ({
        clientWidth: element.clientWidth,
        scrollWidth: element.scrollWidth,
        pageWidth: document.documentElement.scrollWidth,
        viewportWidth: window.innerWidth,
    }));
    expect(dimensions.scrollWidth).toBeGreaterThan(dimensions.clientWidth);
    expect(dimensions.pageWidth).toBeLessThanOrEqual(dimensions.viewportWidth);
    await expect(
        page.getByRole("button", { name: "Dark theme" }),
    ).toBeVisible();
    await page.getByRole("link", { name: "Webhooks" }).scrollIntoViewIfNeeded();
    await page.getByRole("link", { name: "Webhooks" }).click();
    await expect(page.getByRole("heading", { name: "Webhooks" })).toBeVisible();
});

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
    await request.post("/_fixture/corrupt", { data: { wallet: source } });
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

test("simulated payout, running statement and webhook replay use real endpoints", async ({
    page,
    request,
}) => {
    const merchant = await (await request.post("/_fixture/merchant")).json();
    await page.goto("/app#Payouts");
    await page.getByText("Credentials", { exact: true }).click();
    await page.getByLabel("Merchant API key").fill(merchant.key);
    await page.getByLabel("Payout merchant account ID").fill(merchant.account);
    await page.getByLabel("Payout amount").fill("1.25");
    await page.getByRole("button", { name: "Request payout" }).click();
    await expect(page.locator("pre")).toContainText("SETTLED");
    const payout = await page.locator("pre").textContent();
    await page.getByRole("button", { name: "Retry last payout" }).click();
    await expect(page.locator("pre")).toHaveText(payout!);
    await page.getByRole("button", { name: "Inspect payout" }).click();
    await expect
        .poll(async () =>
            JSON.parse((await page.locator("pre").textContent()) ?? "null"),
        )
        .toEqual(JSON.parse(payout!));

    await page.getByRole("link", { name: "Ledger" }).click();
    await page.getByLabel("Account type").selectOption("merchant");
    await page
        .getByLabel("Statement merchant account ID")
        .fill(merchant.account);
    await page.getByLabel("Transaction type").selectOption("PAYOUT");
    await page.getByRole("button", { name: "Load history" }).click();
    const statement = page.getByRole("table", { name: "Committed postings" });
    await expect(statement.getByText("INR -1.25")).toBeVisible();
    await expect(statement.getByText("INR 4.75")).toBeVisible();

    await request.post("/_fixture/deliver");
    await page.getByRole("link", { name: "Webhooks" }).click();
    await page.getByRole("button", { name: "Load deliveries" }).click();
    const delivery = page.getByRole("table", {
        name: "Recent delivery status",
    });
    await expect(delivery.getByText("DELIVERED")).toBeVisible();
    await delivery.getByRole("button").click();
    await expect(page.locator("pre")).toContainText("DELIVERED");
    await page
        .getByRole("button", { name: "Replay delivery", exact: true })
        .click();
    await expect(page.locator("pre")).toContainText("PENDING");
});
