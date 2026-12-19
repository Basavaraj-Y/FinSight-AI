import { useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { Header, Period, Add, Brand } from "../App";
import { categories, payments, summary, today, current, months } from "../data";
import { Ledger, Bars } from "./Dashboard";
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
            {(categories[type] || Object.values(categories).flat()).map((c) => (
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
            min={months.at(-1) + "-01"}
            max={today}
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
export function Editor({ month, setMonth, rows, setRows }) {
  const { id } = useParams(),
    navigate = useNavigate(),
    row = rows.find((r) => r.id === +id);
  const [type, setType] = useState(row?.type || "expense");
  if (id !== "new" && !row)
    return (
      <section>
        Transaction missing. <Link to="/transactions">View transactions</Link>
      </section>
    );
  function save(e) {
    e.preventDefault();
    const form = Object.fromEntries(new FormData(e.currentTarget));
    const next = {
      ...form,
      description: form.description.trim(),
      type,
      id: row?.id || Date.now(),
      amount: Number(form.amount),
    };
    setRows([...rows.filter((r) => r !== row), next]);
    setMonth(next.date.slice(0, 7));
    navigate("/transactions");
  }
  return (
    <>
      <Header
        title={row ? "Edit transaction" : "Add transaction"}
        subtitle="Record an income or expense in your preview ledger."
      />
      <section className="narrow">
        <form onSubmit={save}>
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
                min={months.at(-1) + "-01"}
                max={today}
                defaultValue={
                  row?.date || (month === current ? today : month + "-01")
                }
              />
            </label>
            <label>
              Category
              <select
                key={type}
                required
                name="category"
                defaultValue={row?.type === type ? row.category : ""}
              >
                <option disabled value="">
                  Select category
                </option>
                {categories[type].map((c) => (
                  <option key={c}>{c}</option>
                ))}
              </select>
            </label>
            <label>
              Payment method
              <select name="payment" defaultValue={row?.payment}>
                {payments.map((p) => (
                  <option key={p}>{p}</option>
                ))}
              </select>
            </label>
          </div>
          <label>
            Notes (optional)
            <textarea name="notes" defaultValue={row?.notes} />
          </label>
          <div className="actions">
            <button className="primary">Save transaction</button>
            <Link to="/transactions">Cancel</Link>
            {row && (
              <button
                type="button"
                className="red ml-auto"
                onClick={() => {
                  if (confirm("Delete this preview transaction?")) {
                    setRows(rows.filter((r) => r !== row));
                    navigate("/transactions");
                  }
                }}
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
  const { month, limits, setLimits, rows } = props,
    active = limits[month] || {};
  const [name, select] = useState("Overall");
  function update(value) {
    const next = { ...active };
    if (value) next[name] = value;
    else delete next[name];
    setLimits({ ...limits, [month]: next });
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
          {Object.keys(active).length ? (
            <Bars limits={active} expenses={summary(rows, month).expenses} />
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
                {["Overall", ...categories.expense].map((c) => (
                  <option key={c}>{c}</option>
                ))}
              </select>
            </label>
            <Amount initial={active[name]} />
            <button className="primary">Save budget</button>
            {active[name] && (
              <button
                className="red"
                type="button"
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
  function submit(e) {
    e.preventDefault();
    const { name, email, phone, password, repeat } = Object.fromEntries(
      new FormData(e.currentTarget),
    );
    if (repeat && repeat !== password)
      return setStatus("Passwords do not match.");
    setProfile({
      name: name?.trim() || "Preview User",
      email,
      phone: phone || "",
    });
    if (editing) setStatus("Preview profile saved.");
    else navigate("/");
  }
  return (
    <div className={editing ? "narrow" : "auth"}>
      {!editing && <Brand />}
      <section>
        <h1>{title}</h1>
        <p>
          {editing
            ? "Update your preview details."
            : "Form preview only. Use sample details. No credentials are saved or sent."}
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
                  autoComplete="off"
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
                    autoComplete="off"
                    required
                    name="repeat"
                  />
                </label>
              )}
            </>
          )}
          {status && (
            <div role="status" className={editing ? "green" : "red"}>
              {status}
            </div>
          )}
          <button className="primary">
            {editing
              ? "Save profile"
              : login
                ? "Sign in to preview"
                : "Create preview account"}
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
