export const categories = {
  expense: [
    "Food",
    "Rent",
    "Shopping",
    "Transport",
    "Utilities",
    "Entertainment",
    "Healthcare",
    "Education",
    "Other",
  ],
  income: [
    "Salary",
    "Freelance",
    "Investments",
    "Gift",
    "Refund",
    "Other Income",
  ],
};
export const payments = [
  "UPI",
  "Card",
  "Cash",
  "Net banking",
  "Wallet",
  "Other",
];
export const colors = [
  "#425af5",
  "#20b99b",
  "#ffae47",
  "#9574f7",
  "#67b9fb",
  "#ec778b",
  "#547087",
  "#9bc34a",
  "#cca772",
];
export const money = (n) =>
  Number(n).toLocaleString("en-IN", {
    style: "currency",
    currency: "INR",
    minimumFractionDigits: 0,
    maximumFractionDigits: 2,
  });
export const monthKey = (value, offset = 0) => {
  const [year, month] = value.split("-").map(Number);
  const date = new Date(year, month - 1 + offset, 1);
  return (
    date.getFullYear() + "-" + String(date.getMonth() + 1).padStart(2, "0")
  );
};
export const today = new Date().toLocaleDateString("sv-SE", {
  timeZone: "Asia/Kolkata",
});
export const current = today.slice(0, 7);
export const months = Array.from({ length: 12 }, (_, i) =>
  monthKey(current, -i),
);
export const label = (month, short = false) =>
  new Date(month + "-01T12:00").toLocaleDateString(
    "en-US",
    short ? { month: "short" } : { month: "long", year: "numeric" },
  );
export const total = (rows) =>
  rows.reduce((sum, row) => sum + Math.round(row.amount * 100), 0) / 100;
export function summary(rows, month) {
  const items = rows.filter((r) => r.date.startsWith(month));
  const income = total(items.filter((r) => r.type === "income"));
  const expenses = items.filter((r) => r.type === "expense");
  const expense = total(expenses);
  const balance = income - expense;
  return {
    items,
    income,
    expenses,
    expense,
    balance,
    rate: income ? (balance / income) * 100 : null,
  };
}
export function sample() {
  const rows = [];
  Array.from({ length: 23 }, (_, i) => monthKey(current, i - 22)).forEach(
    (month, index) => {
      const i = (index + 1) % 12;
      const day = month === current ? Number(today.slice(-2)) : 28;
      function add(
        d,
        description,
        category,
        amount,
        payment = "UPI",
        type = "expense",
      ) {
        rows.push({
          id: rows.length + 1,
          date: month + "-" + String(Math.max(1, day - d)).padStart(2, "0"),
          description,
          category,
          amount,
          payment,
          type,
        });
      }
      const scale = [
        0.82, 0.9, 0.87, 1.2, 0.9, 1.13, 0.76, 1.08, 0.87, 1.24, 0.94, 1,
      ][i];
      add(
        27,
        "Monthly salary",
        "Salary",
        [
          52000, 60000, 54000, 74000, 62000, 65000, 54000, 76000, 61000, 82000,
          71000, 80000,
        ][i],
        "Net banking",
        "income",
      );
      add(
        26,
        "Apartment rent",
        "Rent",
        Math.round(15000 * scale),
        "Net banking",
      );
      add(12, "Electricity bill", "Utilities", Math.round(2160 * scale));
      add(10, "BigBasket", "Food", Math.round(6850 * scale), "Card");
      add(7, "Metro pass", "Transport", Math.round(3100 * scale));
      add(6, "Netflix", "Entertainment", 649, "Card");
      add(5, "Myntra", "Shopping", Math.round(5350 * scale), "Card");
      add(3, "Uber ride", "Transport", 320);
      add(
        2,
        "Design project",
        "Freelance",
        5000 + (i % 3) * 1500,
        "UPI",
        "income",
      );
      add(1, "Amazon", "Shopping", 1899, "Card");
      add(0, "Swiggy", "Food", 482);
    },
  );
  return rows;
}
