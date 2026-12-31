CREATE SCHEMA IF NOT EXISTS logistics;
SELECT count(*) FROM logistics.orders_raw;

CREATE OR REPLACE VIEW logistics.orders AS
SELECT 
    order_id,
    MAX(order_date) AS order_date,
    MAX(delivery_status) AS delivery_status,
    MAX(late_delivery_risk) AS late_risk,
    MAX(days_for_shipment_scheduled) AS days_scheduled,
    MAX(days_for_shipping_real) AS days_real,
    MAX(shipping_mode) AS shipping_mode,
    MAX(market) AS market,
    MAX(order_region) AS order_region,
    MAX(order_status) AS order_status
FROM logistics.orders_raw
GROUP BY order_id;

SELECT COUNT(*) FROM logistics.orders;

-- This query calculates the overall On-Time percentage vs Late percentage.


SELECT 
    COUNT(*) AS total_orders,
    SUM(CASE WHEN delivery_status = 'Shipping on time' THEN 1 ELSE 0 END) AS on_time,
    SUM(CASE WHEN delivery_status = 'Late delivery' THEN 1 ELSE 0 END) AS late,
    ROUND(100.0 * SUM(CASE WHEN delivery_status = 'Shipping on time' THEN 1 ELSE 0 END) / COUNT(*), 2) AS on_time_percentage
FROM logistics.orders
WHERE delivery_status != 'Shipping canceled';

-- This query breaks down the late rate by Shipping Mode 
-- to see which delivery method is failing the most.

SELECT 
    shipping_mode,
    COUNT(*) AS total_orders,
    SUM(CASE WHEN late_risk = 1 THEN 1 ELSE 0 END) AS late_orders,
    ROUND(100.0 * SUM(CASE WHEN late_risk = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS late_percentage,
    ROUND(AVG(days_real - days_scheduled), 2) AS avg_days_late
FROM logistics.orders
WHERE delivery_status != 'Shipping canceled'
GROUP BY shipping_mode
ORDER BY late_percentage DESC;

-- This query looks at which regions have the highest late rates.


SELECT 
    order_region,
    COUNT(*) AS total_orders,
    SUM(CASE WHEN late_risk = 1 THEN 1 ELSE 0 END) AS late_orders,
    ROUND(100.0 * SUM(CASE WHEN late_risk = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS late_percentage,
    ROUND(AVG(days_real - days_scheduled), 2) AS avg_days_late
FROM logistics.orders
WHERE delivery_status != 'Shipping canceled'
GROUP BY order_region
ORDER BY late_percentage DESC
LIMIT 10;

