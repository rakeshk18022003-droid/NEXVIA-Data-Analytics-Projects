import os
import pandas as pd

PII = ["Customer Email", "Customer Password"]
DROP = ["Product Description", "Order Zipcode"]

def parse_dates(df, col):
    raw = df[col].astype(str)
    a = pd.to_datetime(raw, format="%m/%d/%Y %H:%M", errors="coerce")
    b = pd.to_datetime(raw, format="%d-%m-%Y %H:%M", errors="coerce")
    return a.fillna(b)

def clean_orders(path):
    # Read the raw CSV
    df = pd.read_csv(path, encoding="latin-1")
    
    # Drop PII and empty columns
    df = df.drop(columns=[c for c in PII + DROP if c in df.columns])
    
    # Parse the mixed dates
    df["order_date"] = parse_dates(df, "order date (DateOrders)")
    df["shipping_date"] = parse_dates(df, "shipping date (DateOrders)")
    
    # Drop the old raw date columns
    df = df.drop(columns=["order date (DateOrders)", "shipping date (DateOrders)"])
    
    # Clean column names (lowercase, replace spaces with underscores)
    df.columns = [c.strip().lower().replace(" ", "_").replace("(", "").replace(")", "") for c in df.columns]
    
    return df

if __name__ == "__main__":
    # Create the data folder if it doesn't exist
    os.makedirs("data", exist_ok=True)
    
    # Run the cleaning function
    print("Cleaning data...")
    cleaned_df = clean_orders("DataCoSupplyChainDataset.csv")
    
    # Save to the data folder
    output_path = os.path.join("data", "orders_clean.csv")
    cleaned_df.to_csv(output_path, index=False)
    
    print(f"Success! Saved {cleaned_df.shape} to {output_path}")



