import os
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy import text

DB_URL = "postgresql://postgres:YOURPASSWORD@localhost:5433/logistics_db"

def load_data():
    CSV_PATH = "data/orders_clean.csv" 
    
    print(f"Reading data from {CSV_PATH}...")
    df = pd.read_csv(CSV_PATH, parse_dates=["order_date", "shipping_date"])
    
    print("Connecting to PostgreSQL...")
    engine = create_engine(DB_URL)
    
    # Safely drop the views before replacing the table
    with engine.connect() as conn:
        conn.execute(text("DROP VIEW IF EXISTS logistics.orders CASCADE;"))
        conn.execute(text("DROP VIEW IF EXISTS logistics.map_data CASCADE;"))
        conn.commit()
    
    print("Uploading to table 'logistics.orders_raw'...")
    df.to_sql("orders_raw", engine, schema="logistics", if_exists="replace", index=False)
    
    print(f"Success! Loaded {df.shape[0]} rows and {df.shape[1]} columns.")
    print("IMPORTANT: You must re-run the SQL script to recreate your Views (logistics.orders).")

if __name__ == "__main__":
    load_data()