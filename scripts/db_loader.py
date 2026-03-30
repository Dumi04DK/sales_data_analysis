"""
db_loader.py
------------
Loads cleaned_sales.csv into a SQLite database using the star-schema
defined in sql/schema.sql, then creates all views from sql/views.sql.
"""

import sqlite3
import pandas as pd
import os

BASE_DIR   = os.path.dirname(__file__)
CLEAN_PATH = os.path.join(BASE_DIR, "../data/cleaned_sales.csv")
DB_PATH    = os.path.join(BASE_DIR, "../data/sales.db")
SCHEMA_SQL = os.path.join(BASE_DIR, "../sql/schema.sql")
VIEWS_SQL  = os.path.join(BASE_DIR, "../sql/views.sql")


def run_script(conn: sqlite3.Connection, path: str):
    """Execute a multi-statement SQL file."""
    with open(path, "r") as f:
        conn.executescript(f.read())


def upsert_dim(conn, table: str, col: str, values) -> dict:
    """Insert unique values into a dimension table; return name→id map."""
    cur = conn.cursor()
    col_name = col.replace("_name", "").replace("_id", "")  # strip suffix
    for v in sorted(v for v in set(values) if pd.notna(v)):
        cur.execute(f"INSERT OR IGNORE INTO {table} ({col}) VALUES (?)", (v,))
    conn.commit()
    rows = cur.execute(f"SELECT {col}, rowid FROM {table}").fetchall()
    return {r[0]: r[1] for r in rows}


def load(df: pd.DataFrame, conn: sqlite3.Connection):
    print("  Building dimension tables …")

    # Dimensions
    product_map  = {}
    cur = conn.cursor()
    for _, row in df[["product", "category"]].drop_duplicates().iterrows():
        cur.execute(
            "INSERT OR IGNORE INTO dim_product (product_name, category) VALUES (?,?)",
            (row["product"], row["category"])
        )
    conn.commit()
    rows = cur.execute("SELECT product_name, product_id FROM dim_product").fetchall()
    product_map = {r[0]: r[1] for r in rows}

    region_map  = upsert_dim(conn, "dim_region",   "region_name",  df["region"].unique())
    rep_map     = upsert_dim(conn, "dim_sales_rep", "rep_name",     df["sales_rep"].unique())
    channel_map = upsert_dim(conn, "dim_channel",   "channel_name", df["channel"].unique())

    # Date dimension
    print("  Building date dimension …")
    dates = df["date"].dt.date.unique()
    cur = conn.cursor()
    for d in dates:
        ts = pd.Timestamp(d)
        cur.execute(
            """INSERT OR IGNORE INTO dim_date
               (date_key, year, quarter, month, month_name, day, weekday, is_weekend)
               VALUES (?,?,?,?,?,?,?,?)""",
            (
                str(d),
                ts.year, ts.quarter, ts.month,
                ts.strftime("%B"), ts.day,
                ts.strftime("%A"),
                int(ts.dayofweek >= 5)
            )
        )
    conn.commit()

    # Fact table
    print(f"  Inserting {len(df):,} rows into fact_sales …")
    cur = conn.cursor()
    for _, row in df.iterrows():
        cur.execute(
            """INSERT OR IGNORE INTO fact_sales
               (transaction_id, date_key, product_id, region_id, rep_id,
                channel_id, unit_price, quantity, discount_pct,
                revenue, cost, profit, profit_margin)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (
                row["transaction_id"],
                str(row["date"].date()),
                product_map[row["product"]],
                region_map[row["region"]],
                rep_map[row["sales_rep"]],
                channel_map[row["channel"]],
                float(row["unit_price"]),
                int(row["quantity"]),
                float(row["discount_pct"]),
                float(row["revenue"]),
                float(row["cost"]),
                float(row["profit"]),
                float(row["profit_margin"]),
            )
        )
    conn.commit()
    print("  ✓ Fact table loaded")


def main():
    print("\n🗄️  DATABASE LOADER")
    print("=" * 40)

    df = pd.read_csv(CLEAN_PATH, parse_dates=["date"])
    print(f"  Read {len(df):,} clean rows")

    # Remove existing DB for clean load
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")

    print("  Running schema.sql …")
    run_script(conn, SCHEMA_SQL)

    load(df, conn)

    print("  Creating views …")
    run_script(conn, VIEWS_SQL)

    # Sanity check
    n = conn.execute("SELECT COUNT(*) FROM fact_sales").fetchone()[0]
    print(f"\n✅  Database ready → {DB_PATH}  ({n:,} fact rows)")

    conn.close()


if __name__ == "__main__":
    main()
