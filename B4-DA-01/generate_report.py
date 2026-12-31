import pandas as pd
from sqlalchemy import create_engine
from datetime import datetime

DB_URL = "postgresql+psycopg2://postgres:YOURPASSWORD@localhost:5433/revenue_radar"

def generate_executive_report():
    engine = create_engine(DB_URL)
    today = datetime.now().strftime("%Y-%m-%d")

    # 1. MRR Bridge
    bridge = pd.read_sql("SELECT * FROM rr.mrr_bridge ORDER BY mrr DESC;", engine)

    # 2. Overall KPIs
    kpi = pd.read_sql("""
        SELECT
            SUM("Monthly_Recurring_Revenue") AS total_mrr,
            COUNT(*) AS total_customers,
            SUM(CASE WHEN "Is_Churned" = 1 THEN 1 ELSE 0 END) AS churned,
            ROUND(100.0 * SUM(CASE WHEN "Is_Churned" = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS churn_rate_pct
        FROM rr.customers_raw;
    """, engine)

    # 3. Top churn drivers (plan tier)
    plan = pd.read_sql("""
        SELECT "Plan_Tier",
               COUNT(*) AS customers,
               SUM(CASE WHEN "Is_Churned" = 1 THEN 1 ELSE 0 END) AS churned,
               ROUND(100.0 * SUM(CASE WHEN "Is_Churned" = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS churn_rate_pct
        FROM rr.customers_raw
        GROUP BY 1 ORDER BY churn_rate_pct DESC;
    """, engine)

    # 4. Forecast summary (saved from Prophet step)
    forecast = pd.read_csv("data/mrr_forecast_scenarios.csv")
    fc_summary = forecast.groupby("scenario")["yhat"].agg(["sum", "mean"]).round(0).reset_index()

    total_mrr = kpi.loc[0, "total_mrr"]
    churn_rate = kpi.loc[0, "churn_rate_pct"]

    html = f"""
    <html><head><title>RevenueRadar Executive Report - {today}</title>
    <style>
      body {{ font-family: Arial, sans-serif; margin: 40px; color: #1F2937; }}
      h1 {{ color: #1E3A8A; }}
      h2 {{ color: #374151; margin-top: 30px; }}
      .kpis {{ display: flex; gap: 20px; margin: 20px 0; }}
      .kpi {{ border: 1px solid #ddd; border-radius: 8px; padding: 16px; width: 200px; }}
      .kpi .value {{ font-size: 24px; font-weight: bold; }}
      table {{ border-collapse: collapse; width: 100%; margin-top: 10px; }}
      th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
      th {{ background: #f2f2f2; }}
    </style></head><body>
      <h1>RevenueRadar — Executive Report</h1>
      <h2>Date: {today}</h2>

      <div class="kpis">
        <div class="kpi"><div>Total MRR</div><div class="value">${total_mrr:,.0f}</div></div>
        <div class="kpi"><div>Churn Rate</div><div class="value">{churn_rate}%</div></div>
        <div class="kpi"><div>Customers</div><div class="value">{kpi.loc[0, "total_customers"]:,}</div></div>
      </div>

      <h2>MRR Bridge</h2>
      {bridge.to_html(index=False)}

      <h2>Churn by Plan Tier</h2>
      {plan.to_html(index=False)}

      <h2>12-Month Forecast Summary</h2>
      {fc_summary.to_html(index=False)}

      <p><b>Action Required:</b> Prioritize payment recovery (Failed = 14.5% churn), support triage (7+ tickets = 9.85% churn), onboarding for &lt;40% feature adoption (8.82% churn), and seat expansion for &lt;40% utilization (5.93% churn).</p>
    </body></html>
    """

    with open("executive_report.html", "w", encoding="utf-8") as f:
        f.write(html)
    print("Report generated: executive_report.html")

if __name__ == "__main__":
    generate_executive_report()