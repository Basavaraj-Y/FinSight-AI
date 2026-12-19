// Only invoked from the isolated Django LiveServerTestCase.
export async function capture(page, go) {
  const api = process.env.VITE_API_BASE_URL;
  const credentials = {
    email: "screens@example.test",
    password: "Demo-Only!479125",
  };
  const post = async (path, data, token) => {
    const response = await page.request.post(api + path, {
      data,
      headers: token ? { Authorization: "Bearer " + token } : {},
    });
    if (!response.ok())
      throw new Error("Fixture failed at " + path + " " + response.status());
    return response.json();
  };
  await post("/auth/register/", { ...credentials, full_name: "Aarav Sharma" });
  const { access } = await post("/auth/login/", credentials);
  const today = new Date().toLocaleDateString("sv-SE", {
    timeZone: "Asia/Kolkata",
  });
  const [year, month, day] = today.split("-").map(Number);
  const lines = [
    "description,amount,transaction_type,category,transaction_date,payment_method",
  ];
  for (let i = 0; i < 27; i++) {
    const date = new Date(year, month - 27 + i, 1);
    const first = date.toLocaleDateString("sv-SE").slice(0, 8);
    const scale = [1.07, 0.84, 1.11, 0.96, 1.23, 1, 0.89][i % 7];
    function add(desc, amount, cat, d, method = "upi") {
      lines.push(
        [
          desc,
          Math.round(amount),
          cat === "Salary" ? "income" : "expense",
          cat,
          first + String(Math.min(day, d)).padStart(2, "0"),
          method,
        ].join(","),
      );
    }
    add(
      "Salary credit",
      77000 + i * 290 + 6100 * Math.sin(i * 1.7),
      "Salary",
      1,
      "net_banking",
    );
    add("Apartment rent", 16500, "Rent", 2, "net_banking");
    add("Electricity", 2350 * scale, "Utilities", 4);
    add("Metro pass", 2900 * scale, "Transport", 6);
    add("Weekly groceries", 4900 * scale, "Food", 9, "card");
    add("Movie tickets", 640, "Entertainment", 12);
    add("Home furnishings", 5600 * scale, "Shopping", 14, "card");
    add("Cab ride", 315, "Transport", 16);
    add("Dinner with friends", 825 * scale, "Food", 18);
  }
  const upload = await page.request.post(api + "/transactions/import/", {
    headers: { Authorization: "Bearer " + access },
    multipart: {
      file: {
        name: "fictional.csv",
        mimeType: "text/csv",
        buffer: Buffer.from(lines.join("\n")),
      },
    },
  });
  if (!upload.ok() || (await upload.json()).imported !== 243)
    throw new Error("CSV seed failed");
  const cats = await (
    await page.request.get(api + "/transactions/categories/", {
      headers: { Authorization: "Bearer " + access },
    })
  ).json();
  for (const [name, amount] of [
    ["Overall", 45000],
    ["Food", 8000],
    ["Transport", 3000],
    ["Shopping", 9000],
  ]) {
    await post(
      "/budgets/",
      {
        year,
        month,
        amount,
        category: cats.find((c) => c.name === name)?.id ?? null,
      },
      access,
    );
  }
  await page.evaluate(() => sessionStorage.clear());
  await page.setViewportSize({ width: 1440, height: 950 });
  const snap = async (name) => {
    await page.evaluate(() => document.fonts.ready);
    await page.waitForTimeout(1750);
    await page.screenshot({
      path: "../docs/screenshots/" + name + ".png",
      fullPage: true,
    });
  };
  await go("login");
  await snap("login");
  for (const [key, value] of Object.entries(credentials))
    await page.locator('[name="' + key + '"]').fill(value);
  await page.getByRole("button", { name: "Sign in" }).click();
  await page.getByText("Monthly insights").waitFor();
  await go("insights");
  await page.locator("[name=description]").fill("Metro ticket");
  await page.getByText("Suggest category").click();
  await page.getByText("Check expense").click();
  await page.getByText("model confidence").waitFor();
  await page.getByText("Score").waitFor();
  await snap("insights");
  await go("");
  await page.getByText("Monthly insights").waitFor();
  await snap("dashboard");
  await go("budgets");
  await page
    .getByText(/Exceeded/)
    .first()
    .waitFor();
  await snap("budgets");
  await go("prediction");
  await page.getByText(/consecutive months recorded/).waitFor();
  await snap("prediction");
  await go("transactions");
  await snap("transactions");
}
