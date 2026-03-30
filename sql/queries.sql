-- =============================================================
-- queries.sql
-- Named analysis queries used by analyze.py
-- Each block is labelled with a [QUERY_NAME] tag so the Python
-- script can parse and execute them individually.
-- =============================================================


-- [QUERY: revenue_by_month]
-- Monthly revenue trend for time-series chart
SELECT
    year,
    month,
    month_name,
    ROUND(total_revenue, 2) AS revenue,
    ROUND(total_profit,  2) AS profit,
    ROUND(avg_margin_pct,2) AS margin_pct
FROM  vw_monthly_performance
ORDER BY year, month;


-- [QUERY: top_products]
-- Top 10 products by revenue
SELECT
    product_name,
    category,
    units_sold,
    total_revenue,
    total_profit,
    avg_margin_pct
FROM  vw_product_performance
LIMIT 10;


-- [QUERY: category_revenue]
-- Revenue and profit by product category
SELECT
    category,
    SUM(transactions)   AS total_transactions,
    SUM(units_sold)     AS total_units,
    ROUND(SUM(total_revenue), 2) AS total_revenue,
    ROUND(SUM(total_profit),  2) AS total_profit,
    ROUND(AVG(avg_margin_pct),2) AS avg_margin
FROM  vw_product_performance
GROUP BY category
ORDER BY total_revenue DESC;


-- [QUERY: regional_breakdown]
-- Revenue & profit by region
SELECT
    region,
    transactions,
    total_revenue,
    total_profit,
    avg_margin_pct,
    revenue_share_pct
FROM  vw_regional_performance;


-- [QUERY: channel_mix]
-- Channel revenue distribution
SELECT
    channel,
    transactions,
    total_revenue,
    total_profit,
    avg_discount_pct,
    revenue_share_pct
FROM  vw_channel_mix;


-- [QUERY: rep_leaderboard]
-- Top 10 sales reps by revenue
SELECT
    sales_rep,
    transactions,
    units_sold,
    total_revenue,
    total_profit,
    avg_margin_pct,
    avg_discount_pct,
    revenue_rank
FROM  vw_rep_performance
LIMIT 10;


-- [QUERY: discount_impact]
-- How discount bands affect average revenue per transaction
SELECT
    CASE
        WHEN discount_pct = 0           THEN '0% (No Discount)'
        WHEN discount_pct BETWEEN 1 AND 5  THEN '1–5%'
        WHEN discount_pct BETWEEN 6 AND 10 THEN '6–10%'
        WHEN discount_pct BETWEEN 11 AND 15 THEN '11–15%'
        ELSE '16%+'
    END AS discount_band,
    COUNT(*)                           AS transactions,
    ROUND(AVG(revenue), 2)             AS avg_revenue,
    ROUND(AVG(profit_margin), 2)       AS avg_margin_pct,
    ROUND(SUM(revenue), 2)             AS total_revenue
FROM  vw_sales_flat
GROUP BY discount_band
ORDER BY avg_margin_pct DESC;


-- [QUERY: weekend_vs_weekday]
-- Compare sales performance on weekdays vs weekends
SELECT
    CASE is_weekend WHEN 1 THEN 'Weekend' ELSE 'Weekday' END AS day_type,
    COUNT(*)                     AS transactions,
    ROUND(AVG(revenue),  2)      AS avg_revenue_per_txn,
    ROUND(SUM(revenue),  2)      AS total_revenue,
    ROUND(AVG(quantity), 2)      AS avg_quantity
FROM  vw_sales_flat
GROUP BY is_weekend;


-- [QUERY: quarterly_growth]
-- Quarter-over-quarter revenue growth
SELECT
    year,
    quarter,
    ROUND(SUM(revenue), 2) AS quarterly_revenue,
    ROUND(
        (SUM(revenue) - LAG(SUM(revenue)) OVER (ORDER BY year, quarter))
        / LAG(SUM(revenue)) OVER (ORDER BY year, quarter) * 100
    , 2) AS qoq_growth_pct
FROM  vw_sales_flat
GROUP BY year, quarter
ORDER BY year, quarter;


-- [QUERY: kpi_summary]
-- High-level KPI snapshot (used on Power BI summary card)
SELECT
    COUNT(DISTINCT transaction_id)      AS total_transactions,
    ROUND(SUM(revenue),   2)            AS total_revenue,
    ROUND(SUM(profit),    2)            AS total_profit,
    ROUND(AVG(profit_margin), 2)        AS avg_margin_pct,
    ROUND(AVG(revenue),   2)            AS avg_order_value,
    SUM(quantity)                       AS total_units_sold,
    ROUND(AVG(discount_pct), 2)         AS avg_discount_pct,
    COUNT(DISTINCT product)             AS unique_products,
    COUNT(DISTINCT region)              AS unique_regions,
    COUNT(DISTINCT sales_rep)           AS unique_reps
FROM  vw_sales_flat;
