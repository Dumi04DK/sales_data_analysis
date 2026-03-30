"""
analyze.py
----------
Runs SQL queries against the database, prints results as tables,
generates matplotlib charts, and exports a Power BI–ready CSV.
"""

import sqlite3
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import os
import re

BASE_DIR    = os.path.dirname(__file__)
DB_PATH     = os.path.join(BASE_DIR, "../data/sales.db")
QUERIES_SQL = os.path.join(BASE_DIR, "../sql/queries.sql")
OUTPUT_DIR  = os.path.join(BASE_DIR, "../output")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ── Styling ───────────────────────────────────────────────────────────────────
PALETTE   = ["#2563EB", "#10B981", "#F59E0B", "#EF4444", "#8B5CF6", "#EC4899"]
BG        = "#F8FAFC"
sns.set_theme(style="whitegrid", palette=PALETTE)
plt.rcParams.update({
    "figure.facecolor": BG,
    "axes.facecolor":   BG,
    "font.family":      "DejaVu Sans",
    "axes.spines.top":  False,
    "axes.spines.right":False,
})


# ── Query loader ──────────────────────────────────────────────────────────────

def load_queries(path: str) -> dict[str, str]:
    """Parse [QUERY: name] blocks from queries.sql."""
    with open(path) as f:
        text = f.read()
    pattern = r"\[QUERY:\s*(\w+)\](.*?)(?=\[QUERY:|$)"
    matches  = re.findall(pattern, text, re.DOTALL)
    return {name.strip(): sql.strip() for name, sql in matches}


def run(conn, sql: str) -> pd.DataFrame:
    return pd.read_sql_query(sql, conn)


# ── Chart functions ───────────────────────────────────────────────────────────

def chart_revenue_trend(df: pd.DataFrame):
    df["period"] = df["month_name"].str[:3] + " " + df["year"].astype(str)
    fig, ax = plt.subplots(figsize=(12, 5))
    ax.bar(df["period"], df["revenue"], color=PALETTE[0], alpha=0.8, label="Revenue")
    ax2 = ax.twinx()
    ax2.plot(df["period"], df["margin_pct"], color=PALETTE[1], lw=2.5,
             marker="o", markersize=4, label="Margin %")
    ax.set_title("Monthly Revenue & Profit Margin", fontsize=14, fontweight="bold", pad=12)
    ax.set_xlabel("Month"); ax.set_ylabel("Revenue ($)")
    ax2.set_ylabel("Margin %")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}"))
    ax.tick_params(axis="x", rotation=45)
    lines, labels = ax.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax.legend(lines + lines2, labels + labels2, loc="upper left")
    fig.tight_layout()
    path = os.path.join(OUTPUT_DIR, "chart_revenue_trend.png")
    fig.savefig(path, dpi=140, bbox_inches="tight")
    plt.close(fig)
    print(f"  📊 Saved: {path}")


def chart_top_products(df: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(10, 6))
    colors = [PALETTE[0] if i < 3 else "#94A3B8" for i in range(len(df))]
    bars = ax.barh(df["product_name"], df["total_revenue"], color=colors)
    ax.bar_label(bars, fmt="$%.0f", padding=4, fontsize=9)
    ax.set_title("Top 10 Products by Revenue", fontsize=14, fontweight="bold", pad=12)
    ax.set_xlabel("Total Revenue ($)")
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}"))
    ax.invert_yaxis()
    fig.tight_layout()
    path = os.path.join(OUTPUT_DIR, "chart_top_products.png")
    fig.savefig(path, dpi=140, bbox_inches="tight")
    plt.close(fig)
    print(f"  📊 Saved: {path}")


def chart_regional(df: pd.DataFrame):
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    # Bar – revenue
    axes[0].bar(df["region"], df["total_revenue"], color=PALETTE[:len(df)])
    axes[0].set_title("Revenue by Region", fontweight="bold")
    axes[0].set_ylabel("Revenue ($)")
    axes[0].yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}"))
    axes[0].tick_params(axis="x", rotation=30)

    # Pie – share
    axes[1].pie(
        df["revenue_share_pct"], labels=df["region"],
        autopct="%1.1f%%", colors=PALETTE[:len(df)],
        startangle=140, wedgeprops={"edgecolor": "white", "linewidth": 1.5}
    )
    axes[1].set_title("Revenue Share %", fontweight="bold")

    fig.suptitle("Regional Performance", fontsize=14, fontweight="bold", y=1.01)
    fig.tight_layout()
    path = os.path.join(OUTPUT_DIR, "chart_regional.png")
    fig.savefig(path, dpi=140, bbox_inches="tight")
    plt.close(fig)
    print(f"  📊 Saved: {path}")


def chart_channel_mix(df: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(df["channel"], df["total_revenue"], color=PALETTE[:len(df)])
    ax.bar_label(bars, fmt="$%.0f", padding=4, fontsize=9)
    ax.set_title("Revenue by Sales Channel", fontsize=14, fontweight="bold", pad=12)
    ax.set_ylabel("Total Revenue ($)")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}"))
    fig.tight_layout()
    path = os.path.join(OUTPUT_DIR, "chart_channel_mix.png")
    fig.savefig(path, dpi=140, bbox_inches="tight")
    plt.close(fig)
    print(f"  📊 Saved: {path}")


def chart_category_heatmap(df: pd.DataFrame):
    pivot = df[["category", "total_revenue", "total_profit", "avg_margin"]].set_index("category")
    fig, ax = plt.subplots(figsize=(7, 4))
    sns.heatmap(
        pivot.T, annot=True, fmt=".0f", cmap="Blues",
        linewidths=0.5, ax=ax, cbar_kws={"label": "Value"}
    )
    ax.set_title("Category Revenue / Profit / Margin Heatmap", fontsize=13, fontweight="bold")
    fig.tight_layout()
    path = os.path.join(OUTPUT_DIR, "chart_category_heatmap.png")
    fig.savefig(path, dpi=140, bbox_inches="tight")
    plt.close(fig)
    print(f"  📊 Saved: {path}")


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("\n📈 ANALYSIS ENGINE")
    print("=" * 40)

    conn    = sqlite3.connect(DB_PATH)
    queries = load_queries(QUERIES_SQL)

    results = {}
    for name, sql in queries.items():
        results[name] = run(conn, sql)

    # ── Print KPI summary
    kpi = results["kpi_summary"].iloc[0]
    print("\n── KPI Snapshot ─────────────────────────")
    for k, v in kpi.items():
        print(f"  {k:<25}: {v:,.2f}" if isinstance(v, float) else f"  {k:<25}: {v:,}")

    # ── Charts
    print("\n── Generating Charts ────────────────────")
    chart_revenue_trend(results["revenue_by_month"])
    chart_top_products(results["top_products"])
    chart_regional(results["regional_breakdown"])
    chart_channel_mix(results["channel_mix"])
    chart_category_heatmap(results["category_revenue"])

    # ── Power BI export (denormalised flat file)
    pbi_df   = run(conn, "SELECT * FROM vw_sales_flat")
    pbi_path = os.path.join(OUTPUT_DIR, "powerbi_export.csv")
    pbi_df.to_csv(pbi_path, index=False)
    print(f"\n✅  Power BI export → {pbi_path}  ({len(pbi_df):,} rows)")

    # ── Save all query results as CSV for reference
    for name, df in results.items():
        df.to_csv(os.path.join(OUTPUT_DIR, f"query_{name}.csv"), index=False)

    conn.close()
    print("\n✅  Analysis complete")
    return results


if __name__ == "__main__":
    main()
