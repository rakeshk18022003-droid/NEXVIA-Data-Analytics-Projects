# FleetPulse: Logistics Delivery Performance Analytics

## Problem It Solves
Operations teams know deliveries are late but not *why* (weather, loading, traffic, route, etc.). Without identifying the root causes, they cannot fix them. FleetPulse diagnoses delay causes, quantifies financial waste, and delivers automated reports.

## Project Architecture

```text
Raw CSV (180,519 rows)
       ↓
Python ETL (load_data.py) — cleans PII, fixes 71k mixed-format dates
       ↓
PostgreSQL (orders_raw → orders view) — order-level KPI aggregation
       ↓
Python ML (01_data_quality.ipynb) — Random Forest root-cause classification
       ↓
Power BI Dashboard + Automated HTML Report (generate_report.py)

text

## Tech Stack
- **Languages:** Python (pandas, scikit-learn, folium), SQL
- **Database:** PostgreSQL
- **BI Tool:** Power BI Desktop
- **Data Source:** DataCo Supply Chain Dataset (180,519 rows, 53 columns)

## Key Findings
| Metric | Result |
|---|---|
| On-Time Rate | **18.64%** |
| Late Delivery Rate (SLA Breach) | **81.36%** |
| First Class Late Rate | **100%** |
| Second Class Late Rate | **80%** |
| Root Cause #1 | Shipping Mode (51% importance) |
| Root Cause #2 | Scheduled Days (48% importance) |
| Estimated Waste (Second Class) | **$368,220** |
| Model Accuracy (Random Forest) | **69.73%** |

## Data Limitations & Assumptions
The DataCo dataset lacks weather, carrier IDs, customs checkpoints, and dwell-time timestamps. To deliver the project, I used:
- `Shipping Mode` and `Order Region` as proxies for routes/carriers
- `Order Status = COMPLETE` as a proxy for OTIF "In-Full"
- Documented all assumptions in the notebook

## Setup Instructions
1. Clone the repo
2. Install dependencies: `pip install pandas sqlalchemy psycopg2-binary scikit-learn folium`
3. Create PostgreSQL database `logistics_db`
4. Run `python load_data.py` (cleans raw CSV → `data/orders_clean.csv`)
5. Run `python load_to_postgres.py` (uploads to PostgreSQL)
6. Execute `logisticsDB.sql` in pgAdmin (creates schema, views, KPI queries)
7. Run `python generate_report.py` (creates `operations_report.html`)
8. Open `FleetPulse_Dashboard.pbix` in Power BI
9. Open `01_data_quality.ipynb` to see the ML model and analysis


### Final GitHub upload checklist:
- [ ] `README.md` (this text)
- [ ] `01_data_quality.ipynb`
- [ ] `load_data.py`
- [ ] `load_to_postgres.py`
- [ ] `generate_report.py`
- [ ] `logisticsDB.sql`
- [ ] `operations_report.html`
- [ ] `FleetPulse_Dashboard.pbix`
- [ ] `FleetPulse_Presentation.pdf`
