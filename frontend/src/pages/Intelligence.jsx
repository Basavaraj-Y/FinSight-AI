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
import metrics from "../assets/metrics.json";
import csv from "../assets/synthetic_forecast.csv?raw";
const data = csv
  .trim()
  .split("\n")
  .slice(1)
  .map((line) => {
    const [month, actual, predicted] = line.split(",");
    return { month, Actual: +actual, Predicted: +predicted };
  });
export default function Intelligence({ page }) {
  const { classification, anomaly, forecast } = metrics;
  if (page === "insights")
    return (
      <>
        <Header
          title="AI Insights"
          subtitle="Offline model evaluation · Personal insights require a connected account."
        />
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
      <Header
        title="Expense Prediction"
        subtitle="Historical model evaluation · Synthetic INR expenses"
      />
      <section>
        <h3>Actual vs predicted spending</h3>
        <p>Random Forest monthly estimates on held-out data</p>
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
        <p>
          Mean absolute error was {money(forecast.synthetic.forest.mae)}{" "}
          compared with {money(forecast.synthetic.baseline.mae)} for the
          previous-month baseline.
        </p>
      </section>
      <section className="mt-5">
        <h3>Personal forecast unavailable</h3>
        <p>
          Forecasting requires a connected account with 24 consecutive completed
          months of expenses. Preview transactions are excluded.
        </p>
      </section>
    </>
  );
}
