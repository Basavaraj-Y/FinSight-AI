import { useAnalytics } from "../hooks/useAnalytics";
import AnalyticsStatus from "../components/AnalyticsStatus";
import { current, monthKey } from "../data";
import {
  LineChart,
  Line,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
  CartesianGrid,
  Legend,
} from "recharts";
import { Header } from "../App";
import { money, colors } from "../data";
import { useState, useEffect } from "react";
import { api, message } from "../services/api";
import csv from "../assets/synthetic_forecast.csv?raw";
const data = csv
  .trim()
  .split("\n")
  .slice(1)
  .map((line) => {
    const [month, actual, predicted] = line.split(",");
    return { month, Actual: +actual, Predicted: +predicted };
  });
function Check({ expenses }) {
  const classify = !expenses;
  const [result, setResult] = useState(null),
    [busy, setBusy] = useState(false),
    [error, fail] = useState("");
  async function check(e) {
    e.preventDefault();
    const payload = Object.fromEntries(new FormData(e.currentTarget));
    setBusy(true);
    fail("");
    setResult(null);
    try {
      const { data } = await api.post(
        classify ? "ai/classify/" : "ai/detect-anomalies/",
        payload,
      );
      setResult(data);
    } catch (err) {
      fail(message(err));
    } finally {
      setBusy(false);
    }
  }
  return (
    <section>
      <h3>
        {classify
          ? "Suggest an expense category"
          : "Check for unusual spending"}
      </h3>
      {expenses?.length === 0 ? (
        <p>Add an expense to check its amount.</p>
      ) : (
        <form
          onSubmit={check}
          onChange={() => {
            fail("");
            setResult(null);
          }}
        >
          <fieldset disabled={busy} className="grid gap-3 min-w-0">
            {classify ? (
              <label>
                Description
                <input
                  required
                  maxLength={255}
                  name="description"
                  placeholder="Metro ticket"
                />
              </label>
            ) : (
              <label>
                Expense
                <select name="transaction_id">
                  {expenses.map((r) => (
                    <option key={r.id} value={r.id}>
                      {r.date} · {r.description} · {money(r.amount)}
                    </option>
                  ))}
                </select>
              </label>
            )}
            <button className="primary">
              {classify ? "Suggest category" : "Check expense"}
            </button>
          </fieldset>
          {error && <p role="alert">{error}</p>}
          {result && (
            <div role="status">
              {classify ? (
                <b>
                  {result.category} · {(100 * result.confidence).toFixed(1)}%
                  model confidence
                </b>
              ) : (
                <>
                  <b>
                    {result.status === "unusual"
                      ? "Unusual spending"
                      : "Normal spending"}{" "}
                    · Score {result.score.toFixed(4)}
                  </b>
                  <p>{result.explanation}</p>
                  <p>{result.warning || "Based on your earlier expenses."}</p>
                </>
              )}
            </div>
          )}
        </form>
      )}
    </section>
  );
}
function Comparison({ data }) {
  return (
    <div className="plot">
      <ResponsiveContainer>
        <LineChart data={data} margin={{ top: 20, right: 20 }}>
          <CartesianGrid vertical={false} />
          <XAxis
            dataKey="month"
            tickFormatter={(v) => v.slice(0, 7)}
            minTickGap={28}
          />
          <YAxis tickFormatter={(v) => "₹" + v / 1000 + "k"} />
          <Tooltip formatter={money} />
          <Legend />
          {["Actual", "Predicted"].map((k, i) => (
            <Line key={k} dataKey={k} strokeWidth={2} stroke={colors[i]} />
          ))}
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
function PersonalHistory() {
  const state = useAnalytics(monthKey(current, -1), "monthly");
  if (!state.data) return <AnalyticsStatus {...state} />;
  const history = state.data.monthly.map((r) => ({
    month: r.month,
    Actual: r.count ? r.expense : null,
    Predicted: r.predicted,
  }));
  return (
    <section className="mb-5">
      <h3>Your actual vs predicted spending</h3>
      {history.some((r) => r.Predicted !== null && r.Actual !== null) ? (
        <>
          <p>
            Last 12 completed months. Gaps indicate missing entries or
            forecasts.
          </p>
          <Comparison data={history} />
        </>
      ) : (
        <p>
          Comparisons appear after a forecast month ends and you have recorded
          transactions for it.
        </p>
      )}
    </section>
  );
}
function Forecast() {
  const [result, setResult] = useState(null),
    [error, fail] = useState("");
  useEffect(() => {
    const controller = new AbortController();
    api
      .get("ai/forecast/", { signal: controller.signal })
      .then(({ data }) => setResult(data))
      .catch((err) => {
        if (!controller.signal.aborted) fail(message(err));
      });
    return () => controller.abort();
  }, []);
  return (
    <section className="mb-5">
      <h3>Personal forecast {result?.month}</h3>
      {result ? (
        <>
          {result.predicted_expenses !== null && (
            <h2>{money(result.predicted_expenses)}</h2>
          )}
          <p>
            {result.history_months} consecutive months recorded.{" "}
            {result.warning}
          </p>
        </>
      ) : (
        <p>{error || "Loading forecast…"}</p>
      )}
    </section>
  );
}
export default function Intelligence({ page, rows }) {
  const [metrics, setMetrics] = useState(null);
  useEffect(() => {
    api
      .get("ai/model-metrics/")
      .then(({ data }) => setMetrics(data))
      .catch(() => setMetrics(false));
  }, []);
  return (
    <>
      <Header
        title={page === "insights" ? "AI Insights" : "Expense Prediction"}
        subtitle={
          page === "insights"
            ? "Review a description or check a saved expense."
            : "Next month’s estimate based on your completed months."
        }
      />
      {page === "insights" ? (
        <div className="panels mb-5">
          <Check />
          <Check expenses={rows.filter((r) => r.type === "expense")} />
        </div>
      ) : (
        <>
          <Forecast />
          <PersonalHistory />
        </>
      )}
      {metrics ? (
        <Evaluation page={page} metrics={metrics} />
      ) : (
        <p>
          {metrics === false
            ? "Model evaluation unavailable."
            : "Loading model evaluation…"}
        </p>
      )}
    </>
  );
}
function Evaluation({ page, metrics }) {
  const { classification, anomaly, forecast } = metrics;
  if (page === "insights")
    return (
      <>
        <h3 className="mb-3">Model evaluation · Historical test data</h3>
        <div className="panels">
          <section>
            <h3>Expense classification</h3>
            <p>Accuracy on held-out transactions</p>
            {Object.entries(classification).map(([k, v]) => (
              <div className="bar" key={k}>
                <div className="between">
                  <b>
                    {k === "synthetic" ? "Synthetic" : "Public INR"} · {v.rows}{" "}
                    examples
                  </b>
                  {(100 * v.accuracy).toFixed(1)}%
                </div>
                <div className="track">
                  <div
                    style={{
                      width: v.accuracy * 100 + "%",
                      background: colors[0],
                    }}
                  />
                </div>
              </div>
            ))}
            <p>
              Repeated wording makes synthetic examples easier to classify. The
              public sample covers only five categories.
            </p>
          </section>
          <section>
            <h3>Unusual spending</h3>
            <h2>
              {anomaly.public_inr.flagged} of {anomaly.public_inr.test}
            </h2>
            <p>
              Public test expenses flagged by Isolation Forest. An alert means
              the amount deserves a closer look. These records have no verified
              fraud labels.
            </p>
          </section>
        </div>
      </>
    );
  return (
    <>
      <section>
        <h3>Actual vs predicted spending · Synthetic INR benchmark</h3>
        <p>Random Forest monthly estimates on held-out data</p>
        <Comparison data={data} />
        <p>
          Mean absolute error was {money(forecast.synthetic.forest.mae)}{" "}
          compared with {money(forecast.synthetic.baseline.mae)} for the
          previous-month baseline.
        </p>
      </section>
    </>
  );
}
