const { test, expect } = require("@playwright/test");
const path = require("node:path");

const SHOT_DIR = path.resolve(__dirname, "../../test-results");

test.describe("SolarPulse Live E2E", () => {
  test("full monitoring, auth/RBAC, fault ingestion, ticket lifecycle, persistence, and responsive layouts", async ({
    page,
  }) => {
    const consoleErrors = [];
    const failedResponses = [];
    page.on("console", (msg) => {
      if (msg.type() === "error") consoleErrors.push(msg.text());
    });
    page.on("pageerror", (err) => consoleErrors.push(err.message));
    page.on("response", (res) => {
      if (res.status() >= 500) failedResponses.push(`${res.status()} ${res.url()}`);
    });

    await page.setViewportSize({ width: 1280, height: 800 });
    await page.goto("/", { waitUntil: "networkidle" });

    // 1. Initial seeded state & degradation trend visible
    await expect(page.getByText("Mojave Array Alpha")).toBeVisible();
    await expect(page.getByTestId("inverter-card-INV-MJ-01")).toBeVisible();
    await expect(page.getByTestId("inverter-card-INV-MJ-02")).toBeVisible();
    await expect(page.getByTestId("fleet-degradation-slope")).toContainText("/ interval");
    await expect(page.getByRole("img", { name: /Performance ratio trend chart for INV-MJ-01/ })).toBeVisible();
    await page.screenshot({ path: path.join(SHOT_DIR, "01-desktop-initial.png"), fullPage: true });

    // 2. Switch inverter telemetry history
    await page.getByTestId("inverter-card-INV-MJ-02").getByRole("button", { name: "View History" }).click();
    await expect(page.getByRole("heading", { name: /Telemetry History · INV-MJ-02/ })).toBeVisible();

    // 3. Invalid login shows error alert, viewer login enforces read-only RBAC
    await page.getByRole("button", { name: "Sign In" }).click();
    await page.getByLabel("Email").fill("engineer@solarpulse.io");
    await page.getByLabel("Password").fill("wrong-pass");
    await page.getByRole("dialog").getByRole("button", { name: "Sign In", exact: true }).click();
    await expect(page.getByRole("alert")).toContainText("Invalid credentials");

    await page.getByRole("button", { name: "Demo Viewer" }).click();
    await page.getByRole("dialog").getByRole("button", { name: "Sign In", exact: true }).click();
    await expect(page.getByTestId("user-badge")).toContainText("viewer");
    await expect(page.getByRole("button", { name: "Submit Telemetry" })).toBeDisabled();
    await page.getByRole("button", { name: "Sign Out" }).click();

    // 4. Engineer login persists across reload
    await page.getByRole("button", { name: "Sign In" }).click();
    await page.getByRole("button", { name: "Demo Engineer" }).click();
    await page.getByRole("dialog").getByRole("button", { name: "Sign In", exact: true }).click();
    await expect(page.getByTestId("user-badge")).toContainText("engineer");
    await page.reload({ waitUntil: "networkidle" });
    await expect(page.getByTestId("user-badge")).toContainText("engineer");

    // 5. Submit Inverter Trip telemetry -> fault card + ticket created -> persists on reload
    await page.getByRole("button", { name: "Inverter Trip" }).click();
    await page.getByRole("button", { name: "Submit Telemetry" }).click();
    await expect(page.getByTestId("inverter-card-INV-MJ-01")).toContainText("INVERTER_TRIP");
    await expect(page.getByRole("table").last()).toContainText("INV-MJ-01: INVERTER_TRIP");
    await page.screenshot({ path: path.join(SHOT_DIR, "02-desktop-fault-ticket.png"), fullPage: true });

    await page.reload({ waitUntil: "networkidle" });
    await expect(page.getByTestId("inverter-card-INV-MJ-01")).toContainText("INVERTER_TRIP");
    await expect(page.getByRole("table").last()).toContainText("INV-MJ-01: INVERTER_TRIP");

    // 6. Ticket lifecycle: Acknowledge -> Resolve -> Filter -> Persist
    await page.getByRole("button", { name: "Acknowledge" }).first().click();
    await expect(page.getByRole("table").last()).toContainText("acknowledged");
    await page.getByRole("button", { name: "Resolve" }).first().click();
    await expect(page.getByRole("table").last()).toContainText("resolved");

    await page.getByLabel("Status").selectOption("open");
    await expect(page.getByText("No maintenance tickets match the current filters.")).toBeVisible();
    await page.getByLabel("Status").selectOption("resolved");
    await expect(page.getByRole("table").last()).toContainText("INV-MJ-01: INVERTER_TRIP");

    // 7. Recovery telemetry restores INV-MJ-01 online
    await page.getByRole("button", { name: "Normal Sun" }).click();
    await page.getByRole("button", { name: "Submit Telemetry" }).click();
    await expect(page.getByTestId("inverter-card-INV-MJ-01")).toContainText("NONE");

    // 8. Responsive viewports check (tablet & mobile) with zero horizontal overflow
    await page.setViewportSize({ width: 768, height: 1024 });
    const tabletOverflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth);
    expect(tabletOverflow).toBe(false);
    await page.screenshot({ path: path.join(SHOT_DIR, "03-tablet.png"), fullPage: true });

    await page.setViewportSize({ width: 375, height: 812 });
    const mobileOverflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth);
    expect(mobileOverflow).toBe(false);
    await page.screenshot({ path: path.join(SHOT_DIR, "04-mobile.png"), fullPage: true });

    // Ignore expected 401 from intentional wrong-password negative test; check zero console/5xx errors
    const unexpectedErrors = consoleErrors.filter((e) => !e.includes("401"));
    expect(unexpectedErrors).toEqual([]);
    expect(failedResponses).toEqual([]);
  });
});
