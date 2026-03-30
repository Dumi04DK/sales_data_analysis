# 📊 Basic Data Analysis Project (Python & SQL)

## Overview
This project demonstrates end-to-end data analysis using Python and SQL — from raw data ingestion and cleaning through to SQL-driven insights and Power BI-ready exports.

## Project Structure
```
data_analysis_project/
├── data/                   # Raw & cleaned datasets (CSV)
├── scripts/
│   ├── generate_data.py    # Synthetic dataset generator
│   ├── clean_data.py       # Data cleaning & preprocessing
│   ├── analyze.py          # Analysis & insight generation
│   └── db_loader.py        # Load data into SQLite database
├── sql/
│   ├── schema.sql          # Table definitions
│   ├── queries.sql         # Analysis SQL queries
│   └── views.sql           # Reusable SQL views
├── reports/
│   └── report_generator.py # Generate summary report
├── output/                 # Generated reports & exports
└── main.py                 # Orchestrates the full pipeline
```

## Tech Stack
- **Python 3.8+** — Data cleaning, analysis, orchestration
- **SQLite** — Embedded SQL database (swap for PostgreSQL/MySQL in production)
- **pandas** — Data manipulation
- **matplotlib / seaborn** — Visualizations
- **SQL** — Data extraction and aggregation
- **Power BI** — Dashboard layer (connects to `output/powerbi_export.csv`)

## Setup & Run
```bash
pip install pandas matplotlib seaborn tabulate
python main.py
```

## Pipeline
1. `generate_data.py` → creates realistic sales dataset
2. `clean_data.py` → handles nulls, types, duplicates, outliers
3. `db_loader.py` → loads clean data into SQLite via SQL schema
4. `queries.sql` / `views.sql` → SQL analysis layer
5. `analyze.py` → runs queries, produces charts & exports
6. `report_generator.py` → writes final Markdown summary report
