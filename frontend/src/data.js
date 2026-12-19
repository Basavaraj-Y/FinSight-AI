export const payments = {
  upi: "UPI",
  card: "Card",
  cash: "Cash",
  net_banking: "Net banking",
  wallet: "Wallet",
  other: "Other",
};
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
