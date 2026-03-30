"""
clean_data.py
-------------
Cleans raw_sales.csv:
  1. Remove exact duplicates
  2. Standardise column types & formats
  3. Impute / drop missing values
  4. Remove price & revenue outliers (IQR method)
  5. Validate business rules
  6. Save cleaned dataset + a cleaning summary report
"""

import pandas as pd
import numpy as np
import os
import json
from datetime import datetime

RAW_PATH     = os.path.join(os.path.dirname(__file__), "../data/raw_sales.csv")
CLEAN_PATH   = os.path.join(os.path.dirname(__file__), "../data/cleaned_sales.csv")
SUMMARY_PATH = os.path.join(os.path.dirname(__file__), "../output/cleaning_summary.json")


# ── Helpers ───────────────────────────────────────────────────────────────────

def iqr_bounds(series: pd.Series, k: float = 1.5):
    """Return (lower, upper) fence using IQR method."""
    q1, q3 = series.quantile(0.25), series.quantile(0.75)
    iqr     = q3 - q1
    return q1 - k * iqr, q3 + k * iqr


# ── Pipeline steps ────────────────────────────────────────────────────────────

def load(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    print(f"  Loaded  : {len(df):,} rows × {df.shape[1]} cols")
    return df


def remove_duplicates(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    before = len(df)
    df = df.drop_duplicates(subset="transaction_id", keep="first").reset_index(drop=True)
    removed = before - len(df)
    print(f"  Dupes   : {removed} removed")
    return df, {"duplicates_removed": removed}


def fix_types(df: pd.DataFrame) -> pd.DataFrame:
    df["date"]         = pd.to_datetime(df["date"], errors="coerce")
    df["unit_price"]   = pd.to_numeric(df["unit_price"],  errors="coerce")
    df["quantity"]     = pd.to_numeric(df["quantity"],    errors="coerce").astype("Int64")
    df["discount_pct"] = pd.to_numeric(df["discount_pct"], errors="coerce")
    df["revenue"]      = pd.to_numeric(df["revenue"],     errors="coerce")
    df["cost"]         = pd.to_numeric(df["cost"],        errors="coerce")
    df["product"]      = df["product"].str.strip()
    df["category"]     = df["category"].str.strip().str.title()
    df["region"]       = df["region"].str.strip().str.title()
    df["channel"]      = df["channel"].str.strip()
    print("  Types   : fixed")
    return df


def handle_missing(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    before   = len(df)
    missing  = df.isnull().sum().to_dict()

    # Drop rows where critical financial fields are null
    df = df.dropna(subset=["date", "unit_price", "revenue", "quantity"])

    # Impute categoricals with mode
    for col in ["region", "channel", "sales_rep"]:
        mode_val = df[col].mode(dropna=True)
        if not mode_val.empty:
            df[col] = df[col].fillna(mode_val[0])

    print(f"  Missing : {before - len(df)} rows dropped; categoricals imputed")
    return df, {"missing_before": missing, "rows_dropped_missing": before - len(df)}


def remove_outliers(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    before = len(df)
    for col in ["unit_price", "revenue"]:
        lo, hi = iqr_bounds(df[col])
        df = df[(df[col] >= lo) & (df[col] <= hi)]
    removed = before - len(df)
    print(f"  Outliers: {removed} rows removed (IQR)")
    return df.reset_index(drop=True), {"outliers_removed": removed}


def validate_rules(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Business-rule validation."""
    before = len(df)
    df = df[df["quantity"]     >  0]
    df = df[df["unit_price"]   >  0]
    df = df[df["discount_pct"].between(0, 100)]
    df = df[df["revenue"]      >  0]
    removed = before - len(df)
    print(f"  Rules   : {removed} rows failed business validation")
    return df.reset_index(drop=True), {"rule_violations_removed": removed}


def add_derived_columns(df: pd.DataFrame) -> pd.DataFrame:
    df["profit"]       = (df["revenue"] - df["cost"]).round(2)
    df["profit_margin"]= ((df["profit"] / df["revenue"]) * 100).round(2)
    df["year"]         = df["date"].dt.year
    df["month"]        = df["date"].dt.month
    df["quarter"]      = df["date"].dt.quarter
    df["month_name"]   = df["date"].dt.strftime("%B")
    print("  Derived : profit, profit_margin, year, month, quarter added")
    return df


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("\n🧹 DATA CLEANING PIPELINE")
    print("=" * 40)

    summary = {"run_at": datetime.now().isoformat()}

    df = load(RAW_PATH)

    df, s = remove_duplicates(df); summary.update(s)
    df    = fix_types(df)
    df, s = handle_missing(df);   summary.update(s)
    df, s = remove_outliers(df);  summary.update(s)
    df, s = validate_rules(df);   summary.update(s)
    df    = add_derived_columns(df)

    summary["final_rows"]   = len(df)
    summary["final_cols"]   = df.shape[1]
    summary["date_range"]   = [str(df["date"].min().date()), str(df["date"].max().date())]
    summary["total_revenue"]= round(float(df["revenue"].sum()), 2)

    df.to_csv(CLEAN_PATH, index=False)
    os.makedirs(os.path.dirname(SUMMARY_PATH), exist_ok=True)
    with open(SUMMARY_PATH, "w") as f:
        json.dump(summary, f, indent=2)

    print(f"\n✅  Clean data  → {CLEAN_PATH}  ({len(df):,} rows)")
    print(f"✅  Summary     → {SUMMARY_PATH}")
    print(f"\n{'─'*40}")
    print(df.dtypes.to_string())


if __name__ == "__main__":
    main()
