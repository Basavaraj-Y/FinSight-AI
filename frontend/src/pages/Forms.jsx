import { useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { Header, Period, Add, Brand } from "../App";
import { payments, today, current } from "../data";
import {
  api,
  login as signIn,
  account,
  message,
  transaction,
  ledger,
} from "../services/api";
import { useAnalytics } from "../hooks/useAnalytics";
import AnalyticsStatus from "../components/AnalyticsStatus";
import { Ledger, Bars } from "./Dashboard";
function ImportCSV({ setRows, setMonth }) {
  const [busy, setBusy] = useState(false),
    [report, show] = useState(null),
    [error, fail] = useState("");
  async function upload(e) {
    e.preventDefault();
    const form = e.currentTarget;
    setBusy(true);
    fail("");
    show(null);
    try {
      const { data } = await api.post(
        "transactions/import/",
        new FormData(form),
      );
      show(data);
      form.reset();
      try {
        const items = await ledger();
        setRows(items);
        if (items.length)
          setMonth(
            items.reduce((a, b) => (a.id > b.id ? a : b)).date.slice(0, 7),
          );
      } catch {
        fail("Import saved. Reload the page to refresh the ledger.");
      }
    } catch (err) {
      if (err.response?.data?.errors) show(err.response.data);
      else fail(message(err));
    } finally {
      setBusy(false);
    }
  }
  return (
    <details className="mb-5">
      <summary className="cursor-pointer font-bold">Import CSV</summary>
      <p>
        UTF-8 · 500 rows · 1 MiB maximum. Required columns: description, amount,
        transaction_type, category, transaction_date. Use category names and
        YYYY-MM-DD dates. Optional: payment_method, notes. Repeated rows create
        duplicates.
      </p>
      <form onSubmit={upload}>
        <input
          name="file"
          aria-label="CSV file"
          type="file"
          accept=".csv"
          required
        />
        <button className="primary" disabled={busy}>
          {busy ? "Importing…" : "Upload CSV"}
        </button>
      </form>
      {error && <p role="alert">{error}</p>}
      {report && (
        <div role="status">
          {report.imported} imported · {report.rejected} rejected
          {report.errors.map((r) => (
            <p key={r.row}>
              Row {r.row} ·{" "}
              {Object.entries(r.errors)
                .map(([field, v]) => field + ": " + v)
                .join(" · ")}
            </p>
          ))}
        </div>
      )}
    </details>
  );
}
export function Transactions(props) {
  const [q, search] = useState(""),
    [type, setType] = useState(""),
    [cat, setCat] = useState(""),
    [day, setDay] = useState("");
  const items = props.rows.filter(
    (r) =>
      r.date.startsWith(day || props.month) &&
      (!type || type === r.type) &&
      (!cat || cat === r.category) &&
      (r.description + " " + (r.notes || ""))
        .toLowerCase()
        .includes(q.trim().toLowerCase()),
  );
  return (
    <>
      <Header
        title="Transactions"
        subtitle="Select a payment to edit its details."
      >
        <Period
          {...props}
          setMonth={(m) => {
            setDay("");
            props.setMonth(m);
          }}
        />
        <Add />
      </Header>
      <section>
        <ImportCSV setRows={props.setRows} setMonth={props.setMonth} />
        <div className="filters">
          <input
            aria-label="Search"
            placeholder="Search transactions"
            value={q}
            onChange={(e) => search(e.target.value)}
          />
          <select
            aria-label="Type"
            value={type}
            onChange={(e) => {
              setType(e.target.value);
              setCat("");
            }}
          >
            <option value="">All types</option>
            <option value="income">Income</option>
            <option value="expense">Expense</option>
          </select>
          <select
            aria-label="Category"
            value={cat}
            onChange={(e) => setCat(e.target.value)}
          >
            <option value="">All categories</option>
            {props.categories
              .filter((c) => !type || c.kind === type)
              .map((c) => c.name)
              .map((c) => (
                <option key={c}>{c}</option>
              ))}
          </select>
          <input
            aria-label="Filter by day"
            type="date"
            value={day}
            onChange={(e) => {
              setDay(e.target.value);
              if (e.target.value) props.setMonth(e.target.value.slice(0, 7));
            }}
          />
          <button
            onClick={() => {
              setDay("");
              setType("");
              setCat("");
              search("");
            }}
          >
            Reset
          </button>
        </div>
        <Ledger items={items} />
      </section>
    </>
  );
}
function Amount({ initial }) {
  return (
    <label>
      Amount (₹)
      <input
        required
        type="number"
        name="amount"
        min="0.01"
        max="9999999999.99"
        step="0.01"
        placeholder="0.00"
        defaultValue={initial}
      />
    </label>
  );
}
export function Editor({ month, setMonth, rows, setRows, categories }) {
  const { id } = useParams(),
    navigate = useNavigate(),
    row = rows.find((r) => r.id === +id);
  const [type, setType] = useState(row?.type || "expense");
  const [busy, setBusy] = useState(false),
    [error, fail] = useState("");
  const auto = !row && type === "expense";
  if (id !== "new" && !row)
    return (
      <section>
        Transaction missing. <Link to="/transactions">View transactions</Link>
      </section>
    );
  async function save(e) {
    e.preventDefault();
    const f = Object.fromEntries(new FormData(e.currentTarget));
    const payload = {
      description: f.description.trim(),
      amount: f.amount,
      transaction_type: type,
      transaction_date: f.date,
      payment_method: f.payment,
      notes: f.notes,
    };
    if (f.category) payload.category = Number(f.category);
    setBusy(true);
    fail("");
    try {
      const { data } = await (row
        ? api.patch("transactions/" + row.id + "/", payload)
        : api.post("transactions/", payload));
      setRows((prev) => [
        ...prev.filter((r) => r.id !== data.id),
        transaction(data),
      ]);
      setMonth(data.transaction_date.slice(0, 7));
      navigate("/transactions");
    } catch (err) {
      fail(message(err));
      setBusy(false);
    }
  }
  async function remove() {
    if (!confirm("Delete this transaction?")) return;
    setBusy(true);
    try {
      await api.delete("transactions/" + row.id + "/");
      setRows((prev) => prev.filter((r) => r.id !== row.id));
      navigate("/transactions");
    } catch (err) {
      fail(message(err));
      setBusy(false);
    }
  }
  return (
    <>
      <Header
        title={row ? "Edit transaction" : "Add transaction"}
        subtitle="Record income or expenses in INR."
      />
      <section className="narrow">
        {row?.is_ai_classified && (
          <p>
            AI category · {(row.ai_confidence * 100).toFixed(1)}% confidence.
            Select a different category to correct it.
          </p>
        )}
        <form onSubmit={save}>
          {error && <p role="alert">{error}</p>}
          <div className="switch">
            {["expense", "income"].map((k) => (
              <button
                aria-pressed={type === k}
                type="button"
                key={k}
                onClick={() => setType(k)}
              >
                {k}
              </button>
            ))}
          </div>
          <label>
            Description
            <input
              required
              pattern=".*\S.*"
              maxLength={255}
              name="description"
              defaultValue={row?.description}
              placeholder="e.g. Weekly groceries"
            />
          </label>
          <div className="pair">
            <Amount initial={row?.amount} />
            <label>
              Date
              <input
                required
                type="date"
                name="date"

                defaultValue={
                  row?.date || (month === current ? today : month + "-01")
                }
              />
            </label>
            <label>
              Category
              <select
                key={type}
                required={!auto}
                name="category"
                defaultValue={row?.type === type ? row.category_id : ""}
              >
                <option disabled={!auto} value="">
                  {auto ? "Auto-classify with AI" : "Select category"}
                </option>
                {categories
                  .filter((c) => c.kind === type)
                  .map((c) => (
                    <option value={c.id} key={c.id}>
                      {c.name}
                    </option>
                  ))}
              </select>
            </label>
            <label>
              Payment method
              <select name="payment" defaultValue={row?.payment}>
                {Object.entries(payments).map(([k, p]) => (
                  <option key={k} value={k}>
                    {p}
                  </option>
                ))}
              </select>
            </label>
          </div>
          <label>
            Notes (optional)
            <textarea name="notes" defaultValue={row?.notes} />
          </label>
          <div className="actions">
            <button className="primary" disabled={busy}>
              Save transaction
            </button>
            <Link to="/transactions">Cancel</Link>
            {row && (
              <button
                type="button"
                className="red ml-auto"
                disabled={busy}
                onClick={remove}
              >
                Delete
              </button>
            )}
          </div>
        </form>
      </section>
    </>
  );
}
export function Budgets(props) {
  const { month, limits, budgets, setBudgets, categories } = props,
    active = limits[month] || {};
  const status = useAnalytics(month, "categories", budgets);
  const [name, select] = useState("Overall");
  const [busy, setBusy] = useState(false),
    [error, fail] = useState("");
  async function update(value) {
    const [year, m] = month.split("-").map(Number);
    const category =
      categories.find((c) => c.kind === "expense" && c.name === name)?.id ??
      null;
    const existing = budgets.find(
      (b) => b.year === year && b.month === m && b.category === category,
    );
    const path = "budgets/" + (existing ? existing.id + "/" : "");
    setBusy(true);
    fail("");
    try {
      const { data } = await api.request({
        url: path,
        method: !value ? "delete" : existing ? "put" : "post",
        data: value ? { year, month: m, category, amount: value } : undefined,
      });
      setBudgets((prev) => [
        ...prev.filter((b) => b.id !== existing?.id),
        ...(value ? [data] : []),
      ]);
    } catch (err) {
      fail(message(err));
    } finally {
      setBusy(false);
    }
  }
  return (
    <>
      <Header
        title="Budgets"
        subtitle="Compare monthly spending with your limits."
      >
        <Period {...props} />
      </Header>
      <div className="panels">
        <section>
          <h3>Monthly limits</h3>
          {!status.data ? (
            <AnalyticsStatus {...status} />
          ) : status.data.categories.budgets.length ? (
            <Bars budgets={status.data.categories.budgets} />
          ) : (
            <p className="empty">Set a limit to track spending.</p>
          )}
        </section>
        <section>
          <h3>{active[name] ? "Edit budget" : "New budget"}</h3>
          <form
            key={name + month + active[name]}
            onSubmit={(e) => {
              e.preventDefault();
              update(+e.currentTarget.elements.amount.value);
            }}
          >
            <label>
              Budget for
              <select value={name} onChange={(e) => select(e.target.value)}>
                {[
                  "Overall",
                  ...categories
                    .filter((c) => c.kind === "expense")
                    .map((c) => c.name),
                ].map((c) => (
                  <option key={c}>{c}</option>
                ))}
              </select>
            </label>
            <Amount initial={active[name]} />
            {error && <p role="alert">{error}</p>}
            <button disabled={busy} className="primary">
              Save budget
            </button>
            {active[name] && (
              <button
                className="red"
                type="button"
                disabled={busy}
                onClick={() => update(null)}
              >
                Remove limit
              </button>
            )}
          </form>
        </section>
      </div>
    </>
  );
}
export function Account({ mode, profile, setProfile }) {
  const navigate = useNavigate(),
    [status, setStatus] = useState(""),
    editing = mode === "profile",
    login = mode === "login";
  const title = editing ? "Profile" : login ? "Welcome back" : "Create account";
  const [busy, setBusy] = useState(false);
  const query = new URLSearchParams(location.search);
  async function submit(e) {
    e.preventDefault();
    const { name, email, phone, password, repeat } = Object.fromEntries(
      new FormData(e.currentTarget),
    );
    if (repeat && repeat !== password)
      return setStatus("Passwords do not match.");
    setBusy(true);
    setStatus("");
    try {
      if (editing) {
        const { data } = await api.patch("auth/profile/", {
          full_name: name.trim(),
          phone,
        });
        setProfile(account(data));
        setStatus("Profile saved.");
      } else {
        await signIn(email.trim(), password, name?.trim());
        navigate("/", { replace: true });
      }
    } catch (err) {
      setStatus(message(err));
    } finally {
      setBusy(false);
    }
  }
  return (
    <div className={editing ? "narrow" : "auth"}>
      {!editing && <Brand />}
      <section>
        <h1>{title}</h1>
        <p>
          {editing
            ? "Update your personal details."
            : query.has("local")
              ? "Signed out locally. Server revocation could not be confirmed."
              : query.has("expired")
                ? "Session expired. Please sign in again."
                : login
                  ? "Sign in to your FinSight account."
                  : "Start tracking your finances with FinSight."}
        </p>
        <form onSubmit={submit} onChange={() => setStatus("")}>
          {!login && (
            <label>
              Full name
              <input
                required
                pattern=".*\S.*"
                maxLength={150}
                name="name"
                defaultValue={editing ? profile.name : ""}
              />
            </label>
          )}
          <label>
            Email
            <input
              type="email"
              required
              readOnly={editing}
              name="email"
              defaultValue={editing ? profile.email : ""}
            />
          </label>
          {editing ? (
            <>
              <label>
                Phone
                <input
                  type="tel"
                  name="phone"
                  pattern="\+?[0-9]{7,15}"
                  maxLength={15}
                  title="7 to 15 digits, optionally starting with +"
                  defaultValue={profile.phone}
                />
              </label>
              <p>Currency · INR (₹)</p>
            </>
          ) : (
            <>
              <label>
                Password
                <input
                  type="password"
                  autoComplete={login ? "current-password" : "new-password"}
                  minLength={8}
                  required
                  name="password"
                  placeholder="At least 8 characters"
                />
              </label>
              {!login && (
                <label>
                  Confirm password
                  <input
                    type="password"
                    autoComplete={login ? "current-password" : "new-password"}
                    required
                    name="repeat"
                  />
                </label>
              )}
            </>
          )}
          {status && (
            <div
              role="status"
              className={status === "Profile saved." ? "green" : "red"}
            >
              {status}
            </div>
          )}
          <button disabled={busy} className="primary">
            {editing ? "Save profile" : login ? "Sign in" : "Create account"}
          </button>
          {!editing && (
            <Link to={login ? "/register" : "/login"}>
              {login ? "Create an account" : "Back to sign in"}
            </Link>
          )}
        </form>
      </section>
    </div>
  );
}
