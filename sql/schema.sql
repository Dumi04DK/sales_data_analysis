-- =============================================================
-- schema.sql
-- Database schema for the Sales Data Analysis project
-- Compatible with SQLite, PostgreSQL, and MySQL (with minor tweaks)
-- =============================================================

-- Drop tables if they exist (for idempotent re-runs)
DROP TABLE IF EXISTS fact_sales;
DROP TABLE IF EXISTS dim_product;
DROP TABLE IF EXISTS dim_region;
DROP TABLE IF EXISTS dim_sales_rep;
DROP TABLE IF EXISTS dim_channel;
DROP TABLE IF EXISTS dim_date;

-- -------------------------------------------------------------
-- Dimension: Products
-- -------------------------------------------------------------
CREATE TABLE dim_product (
    product_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    product_name TEXT    NOT NULL UNIQUE,
    category     TEXT    NOT NULL
);

-- -------------------------------------------------------------
-- Dimension: Regions
-- -------------------------------------------------------------
CREATE TABLE dim_region (
    region_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    region_name TEXT    NOT NULL UNIQUE
);

-- -------------------------------------------------------------
-- Dimension: Sales Representatives
-- -------------------------------------------------------------
CREATE TABLE dim_sales_rep (
    rep_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    rep_name TEXT    NOT NULL UNIQUE
);

-- -------------------------------------------------------------
-- Dimension: Sales Channels
-- -------------------------------------------------------------
CREATE TABLE dim_channel (
    channel_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    channel_name TEXT    NOT NULL UNIQUE
);

-- -------------------------------------------------------------
-- Dimension: Date (pre-computed calendar table)
-- -------------------------------------------------------------
CREATE TABLE dim_date (
    date_key  TEXT    PRIMARY KEY,   -- ISO format: YYYY-MM-DD
    year      INTEGER NOT NULL,
    quarter   INTEGER NOT NULL,
    month     INTEGER NOT NULL,
    month_name TEXT   NOT NULL,
    day       INTEGER NOT NULL,
    weekday   TEXT    NOT NULL,
    is_weekend INTEGER NOT NULL DEFAULT 0
);

-- -------------------------------------------------------------
-- Fact: Sales Transactions
-- -------------------------------------------------------------
CREATE TABLE fact_sales (
    transaction_id TEXT    PRIMARY KEY,
    date_key       TEXT    NOT NULL REFERENCES dim_date(date_key),
    product_id     INTEGER NOT NULL REFERENCES dim_product(product_id),
    region_id      INTEGER NOT NULL REFERENCES dim_region(region_id),
    rep_id         INTEGER NOT NULL REFERENCES dim_sales_rep(rep_id),
    channel_id     INTEGER NOT NULL REFERENCES dim_channel(channel_id),
    unit_price     REAL    NOT NULL CHECK (unit_price > 0),
    quantity       INTEGER NOT NULL CHECK (quantity > 0),
    discount_pct   REAL    NOT NULL DEFAULT 0 CHECK (discount_pct BETWEEN 0 AND 100),
    revenue        REAL    NOT NULL CHECK (revenue > 0),
    cost           REAL    NOT NULL CHECK (cost >= 0),
    profit         REAL    NOT NULL,
    profit_margin  REAL    NOT NULL
);

-- -------------------------------------------------------------
-- Indexes for common filter/join patterns
-- -------------------------------------------------------------
CREATE INDEX idx_sales_date    ON fact_sales(date_key);
CREATE INDEX idx_sales_product ON fact_sales(product_id);
CREATE INDEX idx_sales_region  ON fact_sales(region_id);
CREATE INDEX idx_sales_rep     ON fact_sales(rep_id);
CREATE INDEX idx_date_year_qtr ON dim_date(year, quarter);
