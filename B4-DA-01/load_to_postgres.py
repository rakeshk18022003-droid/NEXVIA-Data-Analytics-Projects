from sqlalchemy import create_engine, text
import pandas as pd

DB_URL = "postgresql://postgres:YOURPASSWORD@localhost:5433/revenue_radar"

def load_data():
    df = pd.read_csv("data/revenue_clean.csv",
                     parse_dates=["Signup_Date", "Last_Active_Date"])
    engine = create_engine(DB_URL)

    with engine.connect() as conn:
        conn.execute(text("CREATE SCHEMA IF NOT EXISTS rr;"))
        conn.commit()

    df.to_sql("customers_raw", engine, schema="rr",
              if_exists="replace", index=False)
    print(f"Loaded {df.shape} into rr.customers_raw")

if __name__ == "__main__":
    load_data()