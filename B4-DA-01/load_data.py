import os
import pandas as pd

def load_and_clean(path="MP_Synthetics_50000_Rows.csv"):
    df = pd.read_csv(path)

    # Parse dates
    df["Signup_Date"] = pd.to_datetime(df["Signup_Date"], errors="coerce")
    df["Last_Active_Date"] = pd.to_datetime(df["Last_Active_Date"], errors="coerce")

    # Feature adoption: "44%" -> 44.0
    df["Feature_Adoption_Rate"] = (
        df["Feature_Adoption_Rate"].astype(str).str.rstrip("%").astype(float)
    )

    # Seat utilization
    df["Seat_Utilization"] = df["Active_Seats_Used"] / df["Total_Seats_Allowed"]

    # Tenure in days
    df["Tenure_Days"] = (df["Last_Active_Date"] - df["Signup_Date"]).dt.days

    # Signup year-month for cohort analysis
    df["Signup_YearMonth"] = df["Signup_Date"].dt.to_period("M").astype(str)

    # Last active year-month
    df["LastActive_YearMonth"] = df["Last_Active_Date"].dt.to_period("M").astype(str)

    return df

if __name__ == "__main__":
    os.makedirs("data", exist_ok=True)
    df = load_and_clean()
    out = os.path.join("data", "revenue_clean.csv")
    df.to_csv(out, index=False)
    print(f"Saved {df.shape} to {out}")