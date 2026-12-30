-- KPI queries over the cleaned `orders` table.
-- Written in standard SQL; runs as-is on SQLite (demo) and MySQL.

-- Net revenue and orders by region
SELECT
    region,
    COUNT(DISTINCT order_id) AS orders,
    SUM(quantity)            AS units_sold,
    ROUND(SUM(net_amount), 2) AS net_revenue,
    ROUND(SUM(net_amount) / COUNT(DISTINCT order_id), 2) AS avg_order_value
FROM orders
GROUP BY region
ORDER BY net_revenue DESC;

-- Top products by net revenue
SELECT
    product,
    category,
    COUNT(DISTINCT order_id) AS orders,
    SUM(quantity)            AS units_sold,
    ROUND(SUM(net_amount), 2) AS net_revenue
FROM orders
GROUP BY product, category
ORDER BY net_revenue DESC;

-- Monthly trend
SELECT
    order_month,
    COUNT(DISTINCT order_id) AS orders,
    ROUND(SUM(gross_amount), 2)    AS gross_revenue,
    ROUND(SUM(discount_amount), 2) AS discount_total,
    ROUND(SUM(net_amount), 2)      AS net_revenue
FROM orders
GROUP BY order_month
ORDER BY order_month;

-- Channel mix
SELECT
    channel,
    COUNT(DISTINCT order_id) AS orders,
    ROUND(SUM(net_amount), 2) AS net_revenue
FROM orders
GROUP BY channel
ORDER BY net_revenue DESC;
