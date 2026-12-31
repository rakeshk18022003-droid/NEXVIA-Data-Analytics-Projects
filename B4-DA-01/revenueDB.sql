SELECT COUNT(*) FROM rr.customers_raw;
-- 1) MRR Bridge
-- FINDING: How total MRR splits into Retained, Expansion, Contraction, New, and Churned —
-- reveals whether growth is driven by new acquisition or expansion.

CREATE OR REPLACE VIEW rr.mrr_bridge AS
SELECT
    CASE
        WHEN "Is_Churned" = 1 THEN 'Churned'
        WHEN "Signup_Date" >= (SELECT MAX("Signup_Date") - INTERVAL '30 days' FROM rr.customers_raw) THEN 'New'
        WHEN "Seat_Utilization" > 0.75 AND "Plan_Tier" IN ('Pro', 'Enterprise') THEN 'Expansion'
        WHEN "Seat_Utilization" < 0.50 THEN 'Contraction'
        ELSE 'Retained'
    END AS bridge_category,
    COUNT(*) AS customers,
    SUM("Monthly_Recurring_Revenue") AS mrr
FROM rr.customers_raw
GROUP BY 1;

SELECT * FROM rr.mrr_bridge ORDER BY mrr DESC;

-- 2) Cohort Retention & NRR
-- FINDING: How logo retention and net revenue retention (NRR) evolve across
-- monthly signup cohorts — identifies whether newer cohorts retain worse than older ones.

CREATE OR REPLACE VIEW rr.cohort_retention AS
SELECT
    DATE_TRUNC('month', "Signup_Date")::date AS cohort_month,
    COUNT(*) AS cohort_size,
    SUM(CASE WHEN "Is_Churned" = 0 THEN 1 ELSE 0 END) AS active_customers,
    SUM(CASE WHEN "Is_Churned" = 1 THEN 1 ELSE 0 END) AS churned_customers,
    ROUND(100.0 * SUM(CASE WHEN "Is_Churned" = 0 THEN 1 ELSE 0 END) / COUNT(*), 2) AS logo_retention_pct,
    SUM("Monthly_Recurring_Revenue") AS initial_mrr,
    SUM(CASE WHEN "Is_Churned" = 0 THEN "Monthly_Recurring_Revenue" ELSE 0 END) AS retained_mrr,
    ROUND(100.0 * SUM(CASE WHEN "Is_Churned" = 0 THEN "Monthly_Recurring_Revenue" ELSE 0 END)
          / NULLIF(SUM("Monthly_Recurring_Revenue"), 0), 2) AS nrr_pct
FROM rr.customers_raw
GROUP BY 1
ORDER BY 1;

SELECT * FROM rr.cohort_retention ORDER BY cohort_month;

-- 3) Churn rate by plan tier
-- FINDING: Churn rate across Starter / Pro / Enterprise — shows whether lower
-- tiers or higher tiers are leaking more customers (pricing/packaging signal).

SELECT
    "Plan_Tier",
    COUNT(*) AS total_customers,
    SUM(CASE WHEN "Is_Churned" = 1 THEN 1 ELSE 0 END) AS churned,
    ROUND(100.0 * SUM(CASE WHEN "Is_Churned" = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS churn_rate_pct,
    SUM("Monthly_Recurring_Revenue") AS total_mrr
FROM rr.customers_raw
GROUP BY 1
ORDER BY churn_rate_pct DESC;


-- 4) Churn by feature adoption band
-- FINDING: Whether low product adoption predicts churn — compares churn rate
-- across feature-adoption bands.

SELECT
    CASE
        WHEN "Feature_Adoption_Rate" < 40 THEN '<40%'
        WHEN "Feature_Adoption_Rate" < 60 THEN '40–60%'
        WHEN "Feature_Adoption_Rate" < 80 THEN '60–80%'
        ELSE '80–100%'
    END AS adoption_band,
    COUNT(*) AS customers,
    SUM(CASE WHEN "Is_Churned" = 1 THEN 1 ELSE 0 END) AS churned,
    ROUND(100.0 * SUM(CASE WHEN "Is_Churned" = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS churn_rate_pct
FROM rr.customers_raw
GROUP BY 1
ORDER BY 1;


-- 5) Churn by support ticket volume
-- FINDING: Whether high support-ticket volume is a leading churn indicator —
-- compares churn rate across ticket bands.

SELECT
    CASE
        WHEN "Support_Tickets_30d" = 0 THEN '0'
        WHEN "Support_Tickets_30d" <= 2 THEN '1–2'
        WHEN "Support_Tickets_30d" <= 4 THEN '3–4'
        WHEN "Support_Tickets_30d" <= 6 THEN '5–6'
        ELSE '7+'
    END AS ticket_band,
    COUNT(*) AS customers,
    SUM(CASE WHEN "Is_Churned" = 1 THEN 1 ELSE 0 END) AS churned,
    ROUND(100.0 * SUM(CASE WHEN "Is_Churned" = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS churn_rate_pct
FROM rr.customers_raw
GROUP BY 1
ORDER BY 1;


-- 6) Churn by payment status
-- FINDING: Whether failed or pending payments are a leading churn signal —
-- compares churn rate by payment status.

SELECT
    "Payment_Status",
    COUNT(*) AS customers,
    SUM(CASE WHEN "Is_Churned" = 1 THEN 1 ELSE 0 END) AS churned,
    ROUND(100.0 * SUM(CASE WHEN "Is_Churned" = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS churn_rate_pct
FROM rr.customers_raw
GROUP BY 1
ORDER BY churn_rate_pct DESC;

-- 7) Churn by seat utilization
-- FINDING: Whether under-utilized accounts are more likely to churn —
-- compares churn rate across seat-utilization bands.

SELECT
    CASE
        WHEN "Seat_Utilization" < 0.40 THEN '<40%'
        WHEN "Seat_Utilization" < 0.60 THEN '40–60%'
        WHEN "Seat_Utilization" < 0.80 THEN '60–80%'
        ELSE '80–100%'
    END AS utilization_band,
    COUNT(*) AS customers,
    SUM(CASE WHEN "Is_Churned" = 1 THEN 1 ELSE 0 END) AS churned,
    ROUND(100.0 * SUM(CASE WHEN "Is_Churned" = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS churn_rate_pct
FROM rr.customers_raw
GROUP BY 1
ORDER BY 1;


-- 8) MRR by country and industry
-- FINDING: Where revenue is concentrated by geography and industry — identifies
-- which markets carry the most MRR and therefore the most contraction risk.

SELECT "Country",
       COUNT(*) AS customers,
       SUM("Monthly_Recurring_Revenue") AS mrr
FROM rr.customers_raw
GROUP BY 1
ORDER BY mrr DESC
LIMIT 10;

SELECT "Industry",
       COUNT(*) AS customers,
       SUM("Monthly_Recurring_Revenue") AS mrr
FROM rr.customers_raw
GROUP BY 1
ORDER BY mrr DESC;