"""
report_generator.py
-------------------
Reads query results and generates a polished Markdown summary report
with KPIs, tables, and chart references — ready for stakeholders.
"""

import pandas as pd
import sqlite3
import os
from datetime import datetime

BASE_DIR   = os.path.dirname(__file__)
DB_PATH    = os.path.join(BASE_DIR, "../data/sales.db")
OUTPUT_DIR = os.path.join(BASE_DIR, "../output")
REPORT_PATH= os.path.join(OUTPUT_DIR, "analysis_report.md")


def fmt_currency(val):
    return f"${val:,.2f}"

def fmt_pct(val):
    return f"{val:.2f}%"

def df_to_md(df: pd.DataFrame) -> str:
    return df.to_markdown(index=False)


def main():
    print("\n📝 REPORT GENERATOR")
    print("=" * 40)

    conn = sqlite3.connect(DB_PATH)

    kpi      = pd.read_sql("SELECT * FROM vw_sales_flat", conn)
    monthly  = pd.read_sql("SELECT * FROM vw_monthly_performance ORDER BY year, month", conn)
    products = pd.read_sql("SELECT * FROM vw_product_performance LIMIT 5", conn)
    regional = pd.read_sql("SELECT * FROM vw_regional_performance", conn)
    channels = pd.read_sql("SELECT * FROM vw_channel_mix", conn)
    reps     = pd.read_sql("SELECT * FROM vw_rep_performance LIMIT 5", conn)
    conn.close()

    # Aggregate KPIs
    total_revenue   = kpi["revenue"].sum()
    total_profit    = kpi["profit"].sum()
    avg_margin      = kpi["profit_margin"].mean()
    total_txns      = len(kpi)
    avg_order_val   = kpi["revenue"].mean()
    total_units     = kpi["quantity"].sum()
    date_min        = pd.to_datetime(kpi["date"]).min().strftime("%d %b %Y")
    date_max        = pd.to_datetime(kpi["date"]).max().strftime("%d %b %Y")

    lines = []
    A = lines.append

    A(f"# 📊 Sales Data Analysis Report")
    A(f"\n> **Generated:** {datetime.now().strftime('%d %B %Y, %H:%M')}  ")
    A(f"> **Data Range:** {date_min} – {date_max}  ")
    A(f"> **Pipeline:** Python (pandas) → SQLite → Power BI\n")
    A("---\n")

    # ── KPI Cards
    A("## 🔢 Key Performance Indicators\n")
    A("| Metric | Value |")
    A("|--------|-------|")
    A(f"| Total Revenue         | {fmt_currency(total_revenue)} |")
    A(f"| Total Profit          | {fmt_currency(total_profit)} |")
    A(f"| Avg Profit Margin     | {fmt_pct(avg_margin)} |")
    A(f"| Total Transactions    | {total_txns:,} |")
    A(f"| Avg Order Value       | {fmt_currency(avg_order_val)} |")
    A(f"| Total Units Sold      | {int(total_units):,} |")
    A("")

    # ── Monthly trend
    A("---\n")
    A("## 📅 Monthly Revenue Trend\n")
    A("![Monthly Revenue Trend](chart_revenue_trend.png)\n")
    m_display = monthly[["year","month_name","total_revenue","total_profit","avg_margin_pct"]].copy()
    m_display.columns = ["Year","Month","Revenue","Profit","Margin %"]
    m_display["Revenue"] = m_display["Revenue"].apply(fmt_currency)
    m_display["Profit"]  = m_display["Profit"].apply(fmt_currency)
    m_display["Margin %"]= m_display["Margin %"].apply(fmt_pct)
    A(df_to_md(m_display))
    A("")

    # ── Top products
    A("---\n")
    A("## 🏆 Top 5 Products by Revenue\n")
    A("![Top Products](chart_top_products.png)\n")
    p_display = products[["product_name","category","units_sold","total_revenue","avg_margin_pct"]].copy()
    p_display.columns = ["Product","Category","Units","Revenue","Margin %"]
    p_display["Revenue"] = p_display["Revenue"].apply(fmt_currency)
    p_display["Margin %"]= p_display["Margin %"].apply(fmt_pct)
    A(df_to_md(p_display))
    A("")

    # ── Regional
    A("---\n")
    A("## 🌍 Regional Performance\n")
    A("![Regional](chart_regional.png)\n")
    r_display = regional[["region","transactions","total_revenue","total_profit","revenue_share_pct"]].copy()
    r_display.columns = ["Region","Transactions","Revenue","Profit","Share %"]
    r_display["Revenue"] = r_display["Revenue"].apply(fmt_currency)
    r_display["Profit"]  = r_display["Profit"].apply(fmt_currency)
    r_display["Share %"] = r_display["Share %"].apply(fmt_pct)
    A(df_to_md(r_display))
    A("")

    # ── Channel
    A("---\n")
    A("## 📡 Sales Channel Mix\n")
    A("![Channel Mix](chart_channel_mix.png)\n")
    c_display = channels[["channel","transactions","total_revenue","avg_discount_pct","revenue_share_pct"]].copy()
    c_display.columns = ["Channel","Transactions","Revenue","Avg Discount","Share %"]
    c_display["Revenue"]     = c_display["Revenue"].apply(fmt_currency)
    c_display["Avg Discount"]= c_display["Avg Discount"].apply(fmt_pct)
    c_display["Share %"]     = c_display["Share %"].apply(fmt_pct)
    A(df_to_md(c_display))
    A("")

    # ── Top reps
    A("---\n")
    A("## 🥇 Top 5 Sales Representatives\n")
    s_display = reps[["sales_rep","transactions","total_revenue","total_profit","avg_margin_pct","revenue_rank"]].copy()
    s_display.columns = ["Sales Rep","Transactions","Revenue","Profit","Margin %","Rank"]
    s_display["Revenue"] = s_display["Revenue"].apply(fmt_currency)
    s_display["Profit"]  = s_display["Profit"].apply(fmt_currency)
    s_display["Margin %"]= s_display["Margin %"].apply(fmt_pct)
    A(df_to_md(s_display))
    A("")

    # ── Power BI note
    A("---\n")
    A("## 📌 Power BI Integration\n")
    A("The file `output/powerbi_export.csv` contains the fully denormalised flat table.")
    A("Import it into Power BI Desktop as a CSV source and connect the following recommended visuals:\n")
    A("| Visual | Fields |")
    A("|--------|--------|")
    A("| Line Chart       | date → revenue, profit |")
    A("| Bar Chart        | product → total_revenue |")
    A("| Map              | region → revenue |")
    A("| Donut Chart      | channel → revenue_share_pct |")
    A("| Matrix           | sales_rep × category → revenue |")
    A("| KPI Cards        | total_revenue, avg_margin_pct, avg_order_value |")
    A("")
    A("---\n")
    A("*Report generated by the Python & SQL Data Analysis Pipeline.*")

    report_text = "\n".join(lines)
    with open(REPORT_PATH, "w") as f:
        f.write(report_text)

    print(f"✅  Report → {REPORT_PATH}")


if __name__ == "__main__":
    main()
