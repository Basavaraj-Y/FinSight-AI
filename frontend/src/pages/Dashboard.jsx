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
import {
  payments,
  money,
  monthKey,
  label,
  summary,
  total,
  colors,
} from "../data";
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
export function Bars({ limits, expenses }) {
  return Object.entries(limits).map(([name, max], i) => {
    const spent = total(
      expenses.filter((r) => name === "Overall" || r.category === name),
    );
    const percent = (spent / max) * 100;
    return (
      <div key={name} className="bar">
        <div className="between">
          <b>{name}</b>
          <span className={percent > 100 ? "red" : ""}>
            {percent > 100 ? "Exceeded · " : ""}
            {Math.round(percent)}%
          </span>
        </div>
        <div className="track">
          <div
            style={{
              width: Math.min(100, percent) + "%",
              background: percent > 100 ? "#e05260" : colors[i % colors.length],
            }}
          />
        </div>
        <p>
          {money(spent)} of {money(max)}
        </p>
      </div>
    );
  });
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
function Flow({ month, rows }) {
  const [range, setRange] = useState(6);
  const data = Array.from({ length: range }, (_, i) => {
    const m = monthKey(month, i - range + 1),
      s = summary(rows, m);
    return { name: label(m, true), Income: s.income, Expenses: s.expense };
  });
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
function Breakdown({ expenses, expense }) {
  const [hover, setHover] = useState(null);
  const data = [...new Set(expenses.map((r) => r.category))]
    .map((name) => ({
      name,
      value: total(expenses.filter((r) => r.category === name)),
    }))
    .sort((a, b) => b.value - a.value);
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
export default function Dashboard(props) {
  const { month, rows, limits } = props;
  const now = summary(rows, month),
    prev = summary(rows, monthKey(month, -1));
  return (
    <>
      <Header
        title="Dashboard"
        subtitle="Your financial overview for the month."
      >
        <Period {...props} />
        <Add />
      </Header>
      <div className="metrics">
        {[
          ["Net balance", Wallet, "balance"],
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
            base={prev[k]}
          />
        ))}
      </div>
      <div className="panels">
        <Flow {...props} />
        <Breakdown key={month} {...now} />
        <section>
          <div className="between">
            <h3>Recent transactions</h3>
            <Link to="/transactions">
              View all <ArrowRight size={15} />
            </Link>
          </div>
          <Ledger items={now.items.slice(0, 5)} />
        </section>
        <section>
          <div className="between">
            <h3>Budget overview</h3>
            <Link to="/budgets">
              Manage <ArrowRight size={15} />
            </Link>
          </div>
          {Object.keys(limits[month] || {}).length ? (
            <Bars limits={limits[month]} expenses={now.expenses} />
          ) : (
            <p className="empty">No budgets set for this month.</p>
          )}
        </section>
      </div>
    </>
  );
}
