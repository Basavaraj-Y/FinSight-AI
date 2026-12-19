import { useAnalytics } from "../hooks/useAnalytics";
import AnalyticsStatus from "../components/AnalyticsStatus";
import { transaction } from "../services/api";
import { useState } from "react";
import { Link } from "react-router-dom";
import {
  Wallet,
  ArrowDownLeft,
  ArrowUpRight,
  PiggyBank,
  ArrowRight,
  Utensils,
  ShoppingBag,
  Car,
  House,
  Briefcase,
  Receipt,
  Ticket,
  TrendingUp,
  TrendingDown,
} from "lucide-react";
import {
  AreaChart,
  Area,
  ResponsiveContainer,
  CartesianGrid,
  XAxis,
  YAxis,
  Tooltip,
  PieChart,
  Pie,
  Cell,
} from "recharts";
import { Header, Period, Add } from "../App";
import { current, payments, money, label, colors } from "../data";
const icons = {
  Food: Utensils,
  Shopping: ShoppingBag,
  Transport: Car,
  Rent: House,
  Salary: Briefcase,
  Freelance: Briefcase,
  Entertainment: Ticket,
};
export function Ledger({ items }) {
  if (!items.length) return <p className="empty">No transactions found.</p>;
  return (
    <div>
      {items.map((r) => {
        const Icon = icons[r.category] || Receipt;
        return (
          <Link className="entry" key={r.id} to={"/transactions/" + r.id}>
            <i className={"symbol " + r.category}>
              <Icon size={18} />
            </i>
            <div>
              {r.description}
              <p>
                {r.category} · {payments[r.payment]}
                {r.is_ai_classified ? " · AI" : ""}
              </p>
            </div>
            <time>
              {new Date(r.date + "T12:00").toLocaleDateString("en-GB", {
                day: "numeric",
                month: "short",
              })}
            </time>
            <strong className={r.type === "income" ? "green" : ""}>
              {r.type === "income" ? "+" : "−"}
              {money(r.amount)}
            </strong>
          </Link>
        );
      })}
    </div>
  );
}
export function Bars({ budgets }) {
  return budgets.map(
    (
      { name, amount: max, spent, utilization: percent, exceeded, remaining },
      i,
    ) => {
      return (
        <div key={name} className="bar">
          <div className="between">
            <b>{name}</b>
            <span className={exceeded ? "red" : ""}>
              {exceeded ? "Exceeded · " : ""}
              {percent}%
            </span>
          </div>
          <div className="track">
            <div
              style={{
                width: Math.min(100, percent) + "%",
                background: exceeded ? "#e05260" : colors[i % colors.length],
              }}
            />
          </div>
          <p>
            {money(spent)} of {money(max)}
            {exceeded && (
              <strong className="red"> · {money(-remaining)} over</strong>
            )}
          </p>
        </div>
      );
    },
  );
}
function Metric({ name, Icon, value, base, index }) {
  const change = base ? (100 * (value - base)) / Math.abs(base) : null;
  const Trend = change >= 0 ? TrendingUp : TrendingDown;
  return (
    <section className={"metric m" + index}>
      <div className="caption">
        <i>
          <Icon size={18} />
        </i>
        {name}
      </div>
      <h2>
        {value === null
          ? "—"
          : index === 3
            ? value.toFixed(1) + "%"
            : money(value)}
      </h2>
      <div className="delta">
        {change !== null && value !== null ? (
          <>
            <b className={change >= 0 !== (index === 2) ? "green" : "red"}>
              <Trend size={14} />
              {Math.abs(change).toFixed(1)}%
            </b>
            vs last month
          </>
        ) : (
          "No comparison available"
        )}
      </div>
    </section>
  );
}
function Flow({ monthly }) {
  const [range, setRange] = useState(6);
  const data = monthly.slice(-range).map((r) => ({
    name: label(r.month, true),
    Income: r.income,
    Expenses: r.expense,
  }));
  return (
    <section>
      <div className="between">
        <h3>Cash flow</h3>
        <select
          aria-label="Cash flow period"
          value={range}
          onChange={(e) => setRange(+e.target.value)}
        >
          {[3, 6, 12].map((n) => (
            <option key={n} value={n}>
              Last {n} months
            </option>
          ))}
        </select>
      </div>
      <div className="legend">
        <span>
          <i />
          Income
        </span>
        <span>
          <i />
          Expenses
        </span>
      </div>
      <div className="plot">
        <ResponsiveContainer>
          <AreaChart
            data={data}
            margin={{ left: 0, right: 15, top: 10, bottom: 0 }}
          >
            <defs>
              {colors.slice(0, 2).map((c, i) => (
                <linearGradient
                  key={c}
                  id={"fill" + i}
                  x1="0"
                  y1="0"
                  x2="0"
                  y2="1"
                >
                  <stop offset="0%" stopColor={c} stopOpacity={0.2} />
                  <stop offset="100%" stopColor={c} stopOpacity={0} />
                </linearGradient>
              ))}
            </defs>
            <CartesianGrid
              vertical={false}
              strokeDasharray="4 4"
              stroke="#e6eaf2"
            />
            <XAxis dataKey="name" axisLine={false} tickLine={false} dy={9} />
            <YAxis
              width={54}
              tickFormatter={(n) =>
                n >= 1000 ? "₹" + n / 1000 + "k" : "₹" + n
              }
              tickLine={false}
              axisLine={false}
            />
            <Tooltip formatter={money} />
            {["Income", "Expenses"].map((k, i) => (
              <Area
                key={k}
                dataKey={k}
                type="monotone"
                stroke={colors[i]}
                strokeWidth={2.8}
                fill={"url(#fill" + i + ")"}
                activeDot={{ r: 5 }}
                dot={{ r: 3.5, fill: "white", strokeWidth: 2 }}
              />
            ))}
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </section>
  );
}
function Breakdown({ categories, expense }) {
  const [hover, setHover] = useState(null);
  const data = [...categories];
  if (data.length > 5)
    data.splice(4, Infinity, {
      name: "Remaining",
      value: data.slice(4).reduce((t, r) => t + r.value, 0),
    });
  return (
    <section>
      <h3>Spending by category</h3>
      {!expense ? (
        <p className="empty">No expenses this month.</p>
      ) : (
        <div className="breakdown">
          <div className="donut-wrap">
            <ResponsiveContainer>
              <PieChart>
                <Pie
                  data={data}
                  dataKey="value"
                  innerRadius="72%"
                  outerRadius="97%"
                  paddingAngle={2}
                  stroke="none"
                  cornerRadius={4}
                  startAngle={90}
                  endAngle={-270}
                  onMouseEnter={(_, i) => setHover(i)}
                  onMouseLeave={() => setHover(null)}
                >
                  {data.map((r, i) => (
                    <Cell
                      key={i}
                      fill={colors[i]}
                      opacity={hover === null || hover === i ? 1 : 0.45}
                    />
                  ))}
                </Pie>
              </PieChart>
            </ResponsiveContainer>
            <div>
              <p>{data[hover]?.name || "Total spent"}</p>
              <strong>{money(data[hover]?.value ?? expense)}</strong>
            </div>
          </div>
          <div className="key">
            {data.map((r, i) => (
              <div
                key={i}
                onMouseEnter={() => setHover(i)}
                onMouseLeave={() => setHover(null)}
              >
                <i style={{ background: colors[i] }} />
                {r.name}
                <b>{Math.round((100 * r.value) / expense)}%</b>
              </div>
            ))}
          </div>
        </div>
      )}
    </section>
  );
}
function Highlights({ insights, budgets, month }) {
  const {
    expense_change: delta,
    change_percent: change,
    top_category: top,
    top_share: share,
    alerts,
    checked,
  } = insights;
  const exceeded = budgets.filter((b) => b.exceeded);
  return (
    <section className="highlights">
      <div className="between">
        <h3>Monthly insights</h3>
        <Link to="/insights">
          Check an expense <ArrowRight size={15} />
        </Link>
      </div>
      <div className="highlights-grid">
        <div>
          <b>
            {month === current
              ? "Month to date vs last month"
              : "Spending change"}
          </b>
          <p>
            {delta === null ? (
              "Two months of entries needed."
            ) : delta === 0 ? (
              "Same spending as last month."
            ) : (
              <>
                {money(Math.abs(delta))} {delta > 0 ? "more" : "less"} than the
                previous month
                {change !== null ? " (" + Math.abs(change) + "%)" : ""}.
              </>
            )}
          </p>
        </div>
        <div>
          <b>Top category</b>
          <p>
            {top ? (
              <>
                {top.name} accounted for {share}% of spending (
                {money(top.value)}).
              </>
            ) : (
              "No expenses recorded."
            )}
          </p>
        </div>
        <div>
          <b>Spending checks</b>
          <p>
            {checked
              ? alerts.length + " unusual out of " + checked + " checked."
              : "No saved checks for these expenses."}
          </p>
        </div>
      </div>
      {exceeded.map((b) => (
        <Link className="notice red" key={b.id} to="/budgets">
          {b.name} budget exceeded by {money(-b.remaining)}
        </Link>
      ))}
      {alerts.map((a) => (
        <Link
          className="notice"
          key={a.transaction_id}
          to={"/transactions/" + a.transaction_id}
        >
          <b>
            Unusual spending · {a.description} · {money(a.amount)}
          </b>
          <p>
            {a.explanation} {a.warning}
          </p>
        </Link>
      ))}
    </section>
  );
}
export default function Dashboard(props) {
  const { month } = props;
  const state = useAnalytics(month, "summary monthly categories insights");
  const heading = (
    <Header title="Dashboard" subtitle="Your financial overview for the month.">
      <Period {...props} />
      <Add />
    </Header>
  );
  if (!state.data)
    return (
      <>
        {heading}
        <section>
          <AnalyticsStatus {...state} />
        </section>
      </>
    );
  const { summary, monthly, categories, insights } = state.data;
  const { current: now, previous: prev } = summary;
  const { budgets } = categories;
  return (
    <>
      {heading}
      <div className="metrics">
        {[
          ["Net savings", Wallet, "balance"],
          ["Total income", ArrowDownLeft, "income"],
          ["Total expenses", ArrowUpRight, "expense"],
          ["Savings rate", PiggyBank, "rate"],
        ].map(([name, Icon, k], i) => (
          <Metric
            key={k}
            name={name}
            Icon={Icon}
            index={i}
            value={now[k]}
            base={now.count && prev.count ? prev[k] : null}
          />
        ))}
      </div>
      <p className="ledger-note">
        Ledger balance through {label(month)}{" "}
        <strong>{money(summary.ledger_balance)}</strong> · {now.count}{" "}
        {now.count === 1 ? "transaction" : "transactions"} this month
      </p>
      <div className="panels">
        <Flow monthly={monthly} />
        <Breakdown
          key={month}
          categories={categories.categories}
          expense={now.expense}
        />
        <Highlights insights={insights} budgets={budgets} month={month} />
        <section>
          <div className="between">
            <h3>Recent transactions</h3>
            <Link to="/transactions">
              View all <ArrowRight size={15} />
            </Link>
          </div>
          <Ledger items={summary.recent.map(transaction)} />
        </section>
        <section>
          <div className="between">
            <h3>Budget overview</h3>
            <Link to="/budgets">
              Manage <ArrowRight size={15} />
            </Link>
          </div>
          {budgets.length ? (
            <Bars budgets={budgets} />
          ) : (
            <p className="empty">No budgets set for this month.</p>
          )}
        </section>
      </div>
    </>
  );
}
