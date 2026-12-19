import assert from "node:assert/strict";
import { chromium } from "playwright-core";
import { createServer } from "vite";
assert.match(
  process.env.VITE_API_BASE_URL || "",
  /^http:\/\/127\.0\.0\.1:\d+\/api$/,
);
const server = await createServer({
  server: { host: "127.0.0.1", port: 5197, strictPort: true },
});
let browser, page;
try {
  await server.listen();
  browser = await chromium.launch({ channel: "chrome" });
  page = await browser.newPage();
  page.setDefaultTimeout(7000);
  const errors = [];
  page.on("pageerror", (error) => errors.push(error.message));
  const go = async (path) => {
    await page.goto(server.resolvedUrls.local[0] + path);
    await page.waitForSelector("h1");
  };
  const click = (name) => page.getByText(name, { exact: true }).first().click();
  const field = (name) => page.locator('[name="' + name + '"]');
  const button = (name) =>
    page.getByRole("button", { name, exact: true }).click();
  const wait = (text) => page.getByText(text).first().waitFor();
  const email = "browser@example.test",
    password = "Mock-Pine!845735";
  await go("transactions");
  await wait("Welcome back");
  await click("Create an account");
  for (const [name, value] of Object.entries({
    name: "Test User",
    email,
    password,
    repeat: "different",
  }))
    await field(name).fill(value);
  await button("Create account");
  await wait("Passwords do not match.");
  await field("repeat").fill(password);
  await button("Create account");
  await wait("No transactions found.");
  await click("Profile");
  await field("phone").fill("1234567890");
  await button("Save profile");
  await wait("Profile saved.");
  await click("Dashboard");
  await click("Add transaction");
  await button("Save transaction");
  assert.equal(await page.locator("form:invalid").count(), 1);
  await field("description").fill("Metro ticket");
  await field("amount").fill("42.50");
  await button("Save transaction");
  await wait("Metro ticket");
  await page.evaluate(() => {
    const key = "finsight.session";
    const tokens = JSON.parse(sessionStorage.getItem(key));
    sessionStorage.setItem(
      key,
      JSON.stringify({ ...tokens, access: "expired" }),
    );
  });
  const refreshed = page.waitForResponse(
    (r) => r.url().endsWith("auth/refresh/") && r.status() === 200,
  );
  await page.reload();
  await refreshed;
  await wait("Metro ticket");
  await page.getByText("Metro ticket").click();
  await wait("AI category");
  await field("amount").fill("84");
  await field("category").selectOption({ label: "Rent" });
  await button("Save transaction");
  await wait("Rent · UPI");
  await click("Dashboard");
  await wait("−₹84");
  await wait("Rent accounted for 100%");
  await wait("Ledger balance through");
  await click("Manage");
  await field("amount").fill("10");
  await button("Save budget");
  await wait(/Exceeded/);
  await page.reload();
  await wait(/Exceeded/);
  await field("amount").fill("100");
  await button("Save budget");
  await wait("₹84 of ₹100");
  await click("Transactions");
  await click("Import CSV");
  const date = new Date().toLocaleDateString("sv-SE", {
    timeZone: "Asia/Kolkata",
  });
  const header =
    "description,amount,category,transaction_type,transaction_date";
  const csv = [
    header,
    ...Array.from(
      { length: 21 },
      (_, i) => "Lunch " + i + ",40,Food,expense," + date,
    ),
    "Bad,0,Food,expense," + date,
  ].join("\n");
  await field("file").setInputFiles({
    name: "sample.csv",
    mimeType: "text/csv",
    buffer: Buffer.from(csv),
  });
  await button("Upload CSV");
  await wait("21 imported");
  await wait("Row 23");
  await page.waitForFunction(
    () => document.querySelectorAll(".entry").length === 22,
  );
  await page.getByText("Metro ticket").click();
  page.once("dialog", (dialog) => dialog.accept());
  await button("Delete");
  await wait("Lunch 20");
  assert.equal(await page.locator(".entry").count(), 21);
  await click("AI Insights");
  await field("description").fill("Pizza delivery");
  await button("Suggest category");
  await wait("model confidence");
  await button("Check expense");
  await wait("Score");
  await wait("Public INR");
  await click("Dashboard");
  await wait("out of 1 checked");
  await wait("Overall budget exceeded by ₹740");
  await wait("Food accounted for 100%");
  const month = page.getByRole("combobox", { name: "Month", exact: true });
  await month.selectOption({ index: 1 });
  await wait("No transactions found.");
  assert.equal(
    await page.getByText("Overall budget exceeded by ₹740").count(),
    0,
  );
  await month.selectOption({ index: 0 });
  await wait("Overall budget exceeded by ₹740");
  await click("Expense Prediction");
  await wait("24 consecutive");
  await wait("Comparisons appear");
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
    ]) {
      await go(path);
      if (path === "") await wait("Monthly insights");
      assert.equal(
        await page.evaluate(() => document.body.scrollWidth > innerWidth),
        false,
        path + " overflows",
      );
    }
  }
  await button("Open menu");
  const revoked = page.waitForResponse(
    (r) => r.url().endsWith("auth/logout/") && r.status() === 204,
  );
  await button("Sign out");
  await revoked;
  await wait("Welcome back");
  await field("email").fill(email);
  await field("password").fill(password);
  await button("Sign in");
  await wait("Lunch 20");
  if (process.env.FINSIGHT_SCREENSHOTS === "1") {
    const { capture } = await import("./screenshots.mjs");
    await capture(page, go);
  }
  assert.deepEqual(errors, []);
  console.log(
    "Passed account, refresh, ledger CRUD, CSV, pagination, budgets, ML, layouts, logout and sign-in.",
  );
} catch (error) {
  if (page) console.log((await page.locator("body").innerText()).slice(0, 550));
  throw error;
} finally {
  await browser?.close();
  await server.close();
}
