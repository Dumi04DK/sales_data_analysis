"""
generate_data.py
----------------
Generates a realistic synthetic sales dataset for analysis.
Simulates 2 years of transactions across regions, products, and sales reps.
"""

import pandas as pd
import numpy as np
import os
import random
from datetime import datetime, timedelta

SEED = 42
np.random.seed(SEED)
random.seed(SEED)

# ── Configuration ────────────────────────────────────────────────────────────
N_ROWS = 2000

REGIONS   = ["North", "South", "East", "West", "Central"]
PRODUCTS  = {
    "Laptop Pro":    {"category": "Electronics",  "base_price": 1200},
    "Wireless Mouse":{"category": "Accessories",  "base_price": 35},
    "Monitor 27\"":  {"category": "Electronics",  "base_price": 450},
    "Keyboard MX":   {"category": "Accessories",  "base_price": 120},
    "Webcam HD":     {"category": "Electronics",  "base_price": 90},
    "Desk Lamp":     {"category": "Office",       "base_price": 55},
    "USB Hub":       {"category": "Accessories",  "base_price": 40},
    "Office Chair":  {"category": "Furniture",    "base_price": 350},
    "Standing Desk": {"category": "Furniture",    "base_price": 700},
    "Headset Pro":   {"category": "Electronics",  "base_price": 180},
}
SALES_REPS = [f"Rep_{i:02d}" for i in range(1, 21)]
CHANNELS   = ["Online", "In-Store", "Partner", "Direct Sales"]


def random_date(start_year=2023, end_year=2024):
    start = datetime(start_year, 1, 1)
    end   = datetime(end_year, 12, 31)
    delta = end - start
    return start + timedelta(days=random.randint(0, delta.days))


def generate_sales_data(n=N_ROWS):
    records = []
    product_names = list(PRODUCTS.keys())

    for i in range(n):
        product_name = random.choice(product_names)
        product_info = PRODUCTS[product_name]
        base_price   = product_info["base_price"]

        # Price varies ±15%
        unit_price   = round(base_price * np.random.uniform(0.85, 1.15), 2)
        quantity     = np.random.randint(1, 20)
        discount_pct = round(random.choice([0, 0, 0, 5, 10, 15, 20]), 2)
        revenue      = round(unit_price * quantity * (1 - discount_pct / 100), 2)

        # Inject ~3% nulls in non-critical fields
        region   = random.choice(REGIONS)   if random.random() > 0.02 else None
        rep      = random.choice(SALES_REPS) if random.random() > 0.02 else None
        channel  = random.choice(CHANNELS)   if random.random() > 0.03 else None

        records.append({
            "transaction_id":  f"TXN-{10000 + i}",
            "date":            random_date().strftime("%Y-%m-%d"),
            "product":         product_name,
            "category":        product_info["category"],
            "region":          region,
            "sales_rep":       rep,
            "channel":         channel,
            "unit_price":      unit_price,
            "quantity":        quantity,
            "discount_pct":    discount_pct,
            "revenue":         revenue,
            "cost":            round(unit_price * quantity * 0.6, 2),  # 60% COGS
        })

    # Inject ~1% duplicate rows
    n_dupes = int(n * 0.01)
    dupes   = random.sample(records, n_dupes)
    records.extend(dupes)
    random.shuffle(records)

    return pd.DataFrame(records)


def main():
    print("🔧 Generating synthetic sales dataset …")
    df = generate_sales_data()
    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../data/raw_sales.csv")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    df.to_csv(out_path, index=False)
    print(f"✅  Saved {len(df):,} rows → {out_path}")
    print(df.head(3).to_string(index=False))


if __name__ == "__main__":
    main()
