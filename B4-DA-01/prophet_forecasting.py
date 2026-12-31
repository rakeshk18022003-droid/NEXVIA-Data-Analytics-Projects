import pandas as pd
from prophet import Prophet
import matplotlib.pyplot as plt

ts = pd.read_csv("data/mrr_timeseries.csv", parse_dates=["ds"])

m = Prophet(yearly_seasonality=True, weekly_seasonality=False, daily_seasonality=False)
m.fit(ts)

future = m.make_future_dataframe(periods=12, freq="MS")
forecast = m.predict(future)

# 3 scenarios
base = forecast[["ds", "yhat"]].tail(12).copy()
base["scenario"] = "Base"

cons = base.copy(); cons["yhat"] *= 0.90; cons["scenario"] = "Conservative"
aggr = base.copy(); aggr["yhat"] *= 1.15; aggr["scenario"] = "Aggressive"

scenarios = pd.concat([cons, base, aggr], ignore_index=True)
scenarios.to_csv("data/mrr_forecast_scenarios.csv", index=False)

# Summary table
summary = scenarios.groupby("scenario")["yhat"].agg(["sum", "mean", "min", "max"]).round(0)
print(summary)

# Plot
plt.figure(figsize=(12, 5))
plt.plot(ts["ds"], ts["y"], label="Actual", color="black", linewidth=2)
for name, color in [("Conservative", "gray"), ("Base", "blue"), ("Aggressive", "green")]:
    sub = scenarios[scenarios["scenario"] == name]
    plt.plot(sub["ds"], sub["yhat"], label=name, color=color)
plt.title("RevenueRadar — 12-Month MRR Forecast (3 Scenarios)")
plt.xlabel("Month"); plt.ylabel("MRR ($)")
plt.legend(); plt.tight_layout(); plt.show()