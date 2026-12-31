import pandas as pd
from sqlalchemy import create_engine

engine = create_engine("postgresql+psycopg2://postgres:YOURPASSWORD@localhost:5433/revenue_radar")
q = """
SELECT DATE_TRUNC('month', "Signup_Date")::date AS ds,
       SUM("Monthly_Recurring_Revenue") AS y
FROM rr.customers_raw
GROUP BY 1 ORDER BY 1;
"""
ts = pd.read_sql(q, engine, parse_dates=["ds"])
ts.to_csv("data/mrr_timeseries.csv", index=False)
print(ts.shape)
print(ts.head())