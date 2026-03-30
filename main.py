"""
main.py
-------
Orchestrates the full data analysis pipeline:

  1. Generate synthetic sales dataset
  2. Clean & validate data
  3. Load into SQLite (star schema)
  4. Run SQL analysis queries
  5. Generate charts & Power BI export
  6. Write Markdown summary report

Run:
    python main.py
"""

import sys
import os
import time

# Make scripts importable
BASE_DIR    = os.path.dirname(__file__)
SCRIPTS_DIR = os.path.join(BASE_DIR, "scripts")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")
sys.path.insert(0, SCRIPTS_DIR)
sys.path.insert(0, REPORTS_DIR)

import generate_data
import clean_data
import db_loader
import analyze
import report_generator


BANNER = r"""
╔══════════════════════════════════════════════════════╗
║   📊 Basic Data Analysis Project — Python & SQL      ║
║   Pipeline: Generate → Clean → Load → Analyse        ║
╚══════════════════════════════════════════════════════╝
"""


def step(n: int, label: str):
    print(f"\n{'═'*54}")
    print(f"  STEP {n}/5  ·  {label}")
    print(f"{'═'*54}")


def main():
    t0 = time.time()
    print(BANNER)

    step(1, "Generate Synthetic Dataset")
    generate_data.main()

    step(2, "Clean & Validate Data")
    clean_data.main()

    step(3, "Load into SQLite Database")
    db_loader.main()

    step(4, "Run SQL Queries & Generate Charts")
    analyze.main()

    step(5, "Generate Summary Report")
    report_generator.main()

    elapsed = time.time() - t0
    print(f"\n{'═'*54}")
    print(f"  ✅  Pipeline complete in {elapsed:.1f}s")
    print(f"{'═'*54}")
    print("\nOutputs:")
    output_dir = os.path.join(BASE_DIR, "output")
    for f in sorted(os.listdir(output_dir)):
        size = os.path.getsize(os.path.join(output_dir, f))
        print(f"  📁 output/{f:<35} ({size:,} bytes)")
    print("\n  Connect output/powerbi_export.csv to Power BI for dashboards.")


if __name__ == "__main__":
    main()
