import { useState, lazy, Suspense } from "react";
import { Routes, Route, NavLink, Link, useLocation } from "react-router-dom";
import {
  LayoutDashboard,
  ArrowLeftRight,
  Sparkles,
  ChartSpline,
  Wallet,
  UserRound,
  LogOut,
  Menu,
  X,
  FlaskConical,
  Plus,
  CalendarDays,
  ChevronDown,
} from "lucide-react";
import { current, months, sample, label } from "./data";
import Dashboard from "./pages/Dashboard";
import { Transactions, Editor, Budgets, Account } from "./pages/Forms";
const Intelligence = lazy(() => import("./pages/Intelligence"));
const links = [
  ["/", "Dashboard", LayoutDashboard],
  ["/transactions", "Transactions", ArrowLeftRight],
  ["/budgets", "Budgets", Wallet],
  ["/insights", "AI Insights", Sparkles],
  ["/prediction", "Expense Prediction", ChartSpline],
  ["/profile", "Profile", UserRound],
];
export function Brand() {
  return (
    <div className="brand">
      <svg width="35" height="35" viewBox="0 0 36 36" aria-hidden="true">
        <rect width="36" height="36" rx="11" fill="#405af5" />
        <path
          d="M8 26V17L13 14V26ZM16 26V12L21 9V26ZM24 26V9L29 6V26Z"
          fill="white"
        />
        <path d="M8 28L29 20V28" fill="#405af5" />
      </svg>
      FinSight <span>AI</span>
    </div>
  );
}
export function Header({ title, subtitle, children }) {
  return (
    <header>
      <div>
        <h1>{title}</h1>
        <p>{subtitle}</p>
      </div>
      <div className="actions">{children}</div>
    </header>
  );
}
export function Add() {
  return (
    <Link className="primary" to="/transactions/new">
      <Plus size={18} />
      Add transaction
    </Link>
  );
}
export function Period({ month, setMonth }) {
  return (
    <div className="period">
      <CalendarDays size={16} />
      <select
        aria-label="Month"
        value={month}
        onChange={(e) => setMonth(e.target.value)}
      >
        {months.map((m) => (
          <option key={m} value={m}>
            {label(m)}
          </option>
        ))}
      </select>
      <ChevronDown size={15} />
    </div>
  );
}
export default function App() {
  const [rows, setRows] = useState(sample),
    [month, setMonth] = useState(current),
    [open, setOpen] = useState(false);
  const [limits, setLimits] = useState({
    [current]: { Overall: 50000, Food: 9500, Shopping: 10000, Transport: 6000 },
  });
  const [profile, setProfile] = useState({
    name: "Aarav Sharma",
    email: "aarav@example.com",
    phone: "",
  });
  const { pathname } = useLocation();
  const props = {
    rows: [...rows].sort((a, b) => b.date.localeCompare(a.date) || b.id - a.id),
    setRows,
    month,
    setMonth,
    limits,
    setLimits,
    profile,
    setProfile,
  };
  if (["/login", "/register"].includes(pathname))
    return <Account key={pathname} mode={pathname.slice(1)} {...props} />;
  return (
    <div className="shell">
      <div className="mobile">
        <Brand />
        <button aria-label="Open menu" onClick={() => setOpen(true)}>
          <Menu />
        </button>
      </div>
      {open && (
        <button
          className="shade"
          aria-label="Close sidebar"
          onClick={() => setOpen(false)}
        />
      )}
      <aside className={open ? "open" : ""}>
        <div className="flex items-center justify-between">
          <Brand />
          <button
            className="dismiss"
            aria-label="Close menu"
            onClick={() => setOpen(false)}
          >
            <X />
          </button>
        </div>
        <nav onClick={() => setOpen(false)}>
          {links.map(([to, title, Icon], i) => (
            <div key={to}>
              {[0, 3, 5].includes(i) && (
                <small>
                  {i === 0 ? "Workspace" : i === 3 ? "Intelligence" : "Account"}
                </small>
              )}
              <NavLink to={to}>
                <Icon size={19} />
                {title}
              </NavLink>
            </div>
          ))}
        </nav>
        <div className="spacer" />
        <div className="demo">
          <strong>
            <FlaskConical size={16} />
            Preview mode
          </strong>
          Sample data only. Changes reset on refresh.
        </div>
        <div className="profile">
          <Link to="/profile" onClick={() => setOpen(false)}>
            <b>
              {profile.name
                .split(" ")
                .map((n) => n[0])
                .join("")
                .slice(0, 2)}
            </b>
            <div>
              {profile.name}
              <p>Personal account</p>
            </div>
          </Link>
          <Link
            aria-label="Sign out"
            title="Sign out"
            to="/login"
            onClick={() => {
              setOpen(false);
              setRows(sample());
              setMonth(current);
              setLimits({});
              setProfile({
                name: "Preview User",
                phone: "",
                email: "preview@example.com",
              });
            }}
          >
            <LogOut size={17} />
          </Link>
        </div>
      </aside>
      <main>
        <Routes>
          <Route path="/" element={<Dashboard {...props} />} />
          <Route path="/transactions" element={<Transactions {...props} />} />
          <Route
            path="/transactions/:id"
            element={<Editor key={pathname} {...props} />}
          />
          <Route path="/budgets" element={<Budgets {...props} />} />
          <Route
            path="/profile"
            element={<Account mode="profile" {...props} />}
          />
          {["insights", "prediction"].map((page) => (
            <Route
              key={page}
              path={"/" + page}
              element={
                <Suspense fallback={<p role="status">Loading evaluation…</p>}>
                  <Intelligence page={page} />
                </Suspense>
              }
            />
          ))}
          <Route
            path="*"
            element={
              <section>
                Page unavailable. <Link to="/">Back to dashboard</Link>
              </section>
            }
          />
        </Routes>
      </main>
    </div>
  );
}
