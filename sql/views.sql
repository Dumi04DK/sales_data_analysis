-- =============================================================
-- views.sql
-- Reusable SQL views for reporting and Power BI connectivity
-- =============================================================

DROP VIEW IF EXISTS vw_sales_flat;
DROP VIEW IF EXISTS vw_monthly_performance;
DROP VIEW IF EXISTS vw_product_performance;
DROP VIEW IF EXISTS vw_regional_performance;
DROP VIEW IF EXISTS vw_rep_performance;
DROP VIEW IF EXISTS vw_channel_mix;

-- -------------------------------------------------------------
-- View 1: Flat denormalised sales table (Power BI source)
-- -------------------------------------------------------------
CREATE VIEW vw_sales_flat AS
SELECT
    f.transaction_id,
    d.date_key         AS date,
    d.year,
    d.quarter,
    d.month,
    d.month_name,
    d.weekday,
    d.is_weekend,
    p.product_name     AS product,
    p.category,
    r.region_name      AS region,
    s.rep_name         AS sales_rep,
    c.channel_name     AS channel,
    f.unit_price,
    f.quantity,
    f.discount_pct,
    f.revenue,
    f.cost,
    f.profit,
    f.profit_margin
FROM  fact_sales     f
JOIN  dim_date       d ON f.date_key   = d.date_key
JOIN  dim_product    p ON f.product_id = p.product_id
JOIN  dim_region     r ON f.region_id  = r.region_id
JOIN  dim_sales_rep  s ON f.rep_id     = s.rep_id
JOIN  dim_channel    c ON f.channel_id = c.channel_id;

-- -------------------------------------------------------------
-- View 2: Monthly revenue & profit trends
-- -------------------------------------------------------------
CREATE VIEW vw_monthly_performance AS
SELECT
    d.year,
    d.month,
    d.month_name,
    COUNT(*)              AS transactions,
    SUM(f.revenue)        AS total_revenue,
    SUM(f.profit)         AS total_profit,
    AVG(f.profit_margin)  AS avg_margin_pct,
    SUM(f.quantity)       AS units_sold
FROM  fact_sales f
JOIN  dim_date   d ON f.date_key = d.date_key
GROUP BY d.year, d.month, d.month_name
ORDER BY d.year, d.month;

-- -------------------------------------------------------------
-- View 3: Product-level performance
-- -------------------------------------------------------------
CREATE VIEW vw_product_performance AS
SELECT
    p.product_name,
    p.category,
    COUNT(*)              AS transactions,
    SUM(f.quantity)       AS units_sold,
    ROUND(AVG(f.unit_price), 2)   AS avg_price,
    ROUND(SUM(f.revenue), 2)      AS total_revenue,
    ROUND(SUM(f.profit),  2)      AS total_profit,
    ROUND(AVG(f.profit_margin), 2) AS avg_margin_pct,
    ROUND(AVG(f.discount_pct), 2)  AS avg_discount_pct
FROM  fact_sales  f
JOIN  dim_product p ON f.product_id = p.product_id
GROUP BY p.product_name, p.category
ORDER BY total_revenue DESC;

-- -------------------------------------------------------------
-- View 4: Regional performance
-- -------------------------------------------------------------
CREATE VIEW vw_regional_performance AS
SELECT
    r.region_name                         AS region,
    COUNT(*)                              AS transactions,
    ROUND(SUM(f.revenue), 2)              AS total_revenue,
    ROUND(SUM(f.profit),  2)              AS total_profit,
    ROUND(AVG(f.profit_margin), 2)        AS avg_margin_pct,
    ROUND(SUM(f.revenue) * 100.0 /
          SUM(SUM(f.revenue)) OVER (), 2) AS revenue_share_pct
FROM  fact_sales f
JOIN  dim_region r ON f.region_id = r.region_id
GROUP BY r.region_name
ORDER BY total_revenue DESC;

-- -------------------------------------------------------------
-- View 5: Sales rep leaderboard
-- -------------------------------------------------------------
CREATE VIEW vw_rep_performance AS
SELECT
    s.rep_name                     AS sales_rep,
    COUNT(*)                       AS transactions,
    SUM(f.quantity)                AS units_sold,
    ROUND(SUM(f.revenue), 2)       AS total_revenue,
    ROUND(SUM(f.profit),  2)       AS total_profit,
    ROUND(AVG(f.profit_margin), 2) AS avg_margin_pct,
    ROUND(AVG(f.discount_pct), 2)  AS avg_discount_pct,
    RANK() OVER (ORDER BY SUM(f.revenue) DESC) AS revenue_rank
FROM  fact_sales    f
JOIN  dim_sales_rep s ON f.rep_id = s.rep_id
GROUP BY s.rep_name
ORDER BY revenue_rank;

-- -------------------------------------------------------------
-- View 6: Channel revenue mix
-- -------------------------------------------------------------
CREATE VIEW vw_channel_mix AS
SELECT
    c.channel_name                        AS channel,
    COUNT(*)                              AS transactions,
    ROUND(SUM(f.revenue), 2)              AS total_revenue,
    ROUND(SUM(f.profit),  2)              AS total_profit,
    ROUND(AVG(f.discount_pct), 2)         AS avg_discount_pct,
    ROUND(SUM(f.revenue) * 100.0 /
          SUM(SUM(f.revenue)) OVER (), 2) AS revenue_share_pct
FROM  fact_sales   f
JOIN  dim_channel  c ON f.channel_id = c.channel_id
GROUP BY c.channel_name
ORDER BY total_revenue DESC;
