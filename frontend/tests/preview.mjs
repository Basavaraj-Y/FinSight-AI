import assert from "node:assert/strict";
import { chromium } from "playwright-core";
import { createServer } from "vite";

const server = await createServer({
  server: { host: "127.0.0.1", port: 0, open: false },
});
let browser;
try {
  await server.listen();
  browser = await chromium.launch({ channel: "chrome" });
  const page = await browser.newPage();
  page.setDefaultTimeout(5000);
  const errors = [];
  page.on("pageerror", (error) => errors.push(error.message));
  const go = async (path) => {
    await page.goto(server.resolvedUrls.local[0] + path);
    await page.waitForSelector("h1");
  };
  const click = (name) => page.getByText(name, { exact: true }).first().click();
  const field = (name) => page.locator('[name="' + name + '"]');
  await go("");
  const balance = () => page.locator(".m0 h2").innerText();
  const before = await balance();
  await click("Add transaction");
  await click("Save transaction");
  assert.equal(await page.locator("form:invalid").count(), 1);
  await field("description").fill("Test snack");
  await field("amount").fill("42.50");
  await field("category").selectOption({ label: "Food" });
  await click("Save transaction");
  await page.getByText("Test snack").waitFor();
  await click("Dashboard");
  assert.notEqual(await balance(), before);
  await page.getByText("Test snack").click();
  await field("amount").fill("84");
  await click("Save transaction");
  await page.getByText("Test snack").click();
  page.once("dialog", (dialog) => dialog.accept());
  await click("Delete");
  await click("Dashboard");
  assert.equal(await balance(), before);
  await click("Manage");
  await field("amount").fill("10");
  await click("Save budget");
  await page
    .getByText(/Exceeded/)
    .first()
    .waitFor();
  await go("register");
  for (const [name, value] of Object.entries({
    name: "Test User",
    email: "user@example.test",
    password: "sample-only",
    repeat: "different",
  }))
    await field(name).fill(value);
  await click("Create preview account");
  await page.getByText("Passwords do not match.").waitFor();
  await field("repeat").fill("sample-only");
  await click("Create preview account");
  await page.locator(".metrics").waitFor();
  for (const width of [1366, 375]) {
    await page.setViewportSize({ width, height: 830 });
    for (const path of [
      "",
      "transactions",
      "transactions/new",
      "insights",
      "prediction",
      "budgets",
      "profile",
      "login",
      "register",
    ]) {
      await go(path);
      assert.equal(
        await page.evaluate(() => document.body.scrollWidth > innerWidth),
        false,
        path + " overflows",
      );
      if (path === "prediction")
        await page.locator(".recharts-line").first().waitFor();
    }
  }
  assert.deepEqual(errors, []);
  console.log(
    "Passed: transaction CRUD, dashboard totals, budgets, validation, registration preview and nine desktop/mobile routes.",
  );
} finally {
  await browser?.close();
  await server.close();
}
