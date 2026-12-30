"""End-to-end pipeline: generate -> clean -> KPIs -> CSVs + SQLite.

Usage:
    python run_pipeline.py              # sample data, writes to outputs/
    python run_pipeline.py --rows 1000  # bigger sample
    python run_pipeline.py --input data/my_orders.csv   # your own CSV
        (must have the same columns as the generated sample)

Outputs (Power BI-ready CSVs + a SQLite database) land in outputs/.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from pipeline.db import load_to_sqlite
from pipeline.etl import clean_orders
from pipeline.generate_sample_data import generate_sample_orders
from pipeline.kpis import kpi_by_channel, kpi_by_product, kpi_by_region, monthly_kpis

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "outputs"


def run(input_path: str | None = None, rows: int = 500,
        output_dir: Path = OUTPUT_DIR) -> dict:
    output_dir.mkdir(parents=True, exist_ok=True)

    if input_path:
        raw = pd.read_csv(input_path, dtype=str, keep_default_na=False)
        raw = raw.replace({"": None})
        for col in ["quantity", "unit_price", "discount_pct"]:
            raw[col] = pd.to_numeric(raw[col], errors="coerce")
        source = f"CSV file: {input_path}"
    else:
        raw = generate_sample_orders(n_rows=rows)
        source = f"generated sample data ({rows} base rows, seed=42)"

    cleaned, report = clean_orders(raw)
    report["source"] = source

    cleaned_out = cleaned.copy()
    cleaned_out["order_date"] = cleaned_out["order_date"].dt.strftime("%Y-%m-%d")
    cleaned_out.to_csv(output_dir / "cleaned_orders.csv", index=False)
    kpi_by_region(cleaned).to_csv(output_dir / "kpi_by_region.csv", index=False)
    kpi_by_product(cleaned).to_csv(output_dir / "kpi_by_product.csv", index=False)
    kpi_by_channel(cleaned).to_csv(output_dir / "kpi_by_channel.csv", index=False)
    monthly_kpis(cleaned).to_csv(output_dir / "monthly_kpis.csv", index=False)

    db_rows = load_to_sqlite(cleaned, output_dir / "orders.db")
    report["rows_loaded_to_sqlite"] = db_rows

    with open(output_dir / "data_quality_report.json", "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)

    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", help="Path to a raw orders CSV (optional)")
    parser.add_argument("--rows", type=int, default=500,
                        help="Base sample rows to generate (default 500)")
    args = parser.parse_args()

    report = run(input_path=args.input, rows=args.rows)
    print("Pipeline complete.")
    for key, value in report.items():
        print(f"  {key}: {value}")
    print(f"Outputs written to {OUTPUT_DIR}/")


if __name__ == "__main__":
    main()
