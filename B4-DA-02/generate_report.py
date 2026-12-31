import pandas as pd
from sqlalchemy import create_engine
from datetime import datetime

# Your database connection
DB_URL = "postgresql://postgres:YOURPASSWORD@localhost:5433/logistics_db"

def generate_daily_report():
    print("Connecting to database...")
    engine = create_engine(DB_URL)
    
    # Query the worst corridors
    query = """
    SELECT 
        shipping_mode,
        order_region,
        COUNT(*) AS total_shipments,
        ROUND(AVG(days_real - days_scheduled), 2) AS avg_variance_days,
        ROUND(SUM(days_real - days_scheduled) * 15, 0) AS estimated_waste_usd
    FROM logistics.orders
    WHERE delivery_status != 'Shipping canceled'
      AND (days_real - days_scheduled) > 0
    GROUP BY shipping_mode, order_region
    ORDER BY estimated_waste_usd DESC
    LIMIT 5;
    """
    df = pd.read_sql(query, engine)
    
    # Generate HTML
    today = datetime.now().strftime("%Y-%m-%d")
    html_content = f"""
    <html>
    <head>
        <title>FleetPulse Operations Report - {today}</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 40px; }}
            h1 {{ color: #1E3A8A; }}
            table {{ border-collapse: collapse; width: 100%; margin-top: 20px; }}
            th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
            th {{ background-color: #f2f2f2; }}
        </style>
    </head>
    <body>
        <h1>FleetPulse Daily Operations Report</h1>
        <h2>Date: {today}</h2>
        <h3>Top 5 Highest Waste Routes</h3>
        {df.to_html(index=False)}
        <br>
        <p><b>Action Required:</b> Please review the routing SLAs for the corridors listed above to reduce estimated transit waste.</p>
    </body>
    </html>
    """
    
    # Save the file in the current folder
    output_path = "operations_report.html"
    
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html_content)
        
    print(f"Report generated successfully: {output_path}")

if __name__ == "__main__":
    generate_daily_report()