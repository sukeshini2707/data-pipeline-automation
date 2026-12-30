# Data Pipeline Automation (Demo)

An end-to-end **ETL + KPI pipeline** in Python: it generates a messy
synthetic sales dataset, cleans it with Pandas, loads it into SQL
(SQLite for the demo, MySQL schema included), computes KPIs in both
Pandas and SQL, and writes **Power BI-ready CSVs**.

> ℹ️ **Honest note:** This is a rebuilt demo version of a project from my
> CV, recreated so the code can be shared and run. All data is
> **synthetic and generated in code** — no real company or customer data,
> and no production claims.

## What it demonstrates

- **Realistic ETL cleaning** — duplicates, missing values, mixed date
  formats, inconsistent casing/whitespace, invalid-row quarantine
- **Data-quality accounting** — every run writes a report of rows in/out,
  duplicates removed, values filled, and rows quarantined (no silent loss)
- **KPIs two ways** — Pandas aggregations *and* equivalent SQL queries
  (`sql/kpi_queries.sql`) over the same cleaned table
- **BI-ready outputs** — tidy CSVs you can load straight into Power BI
- **Reproducible** — seeded sample-data generator; same input every run

## Architecture

```mermaid
flowchart LR
    GEN[Sample data generator<br/>messy synthetic orders] --> ETL[ETL cleaning<br/>Pandas]
    CSV[Your own CSV<br/>optional] --> ETL
    ETL --> DQ[Data-quality report<br/>JSON]
    ETL --> DB[(SQLite demo DB<br/>MySQL schema included)]
    ETL --> KPI[KPI aggregation<br/>Pandas]
    DB --> SQLKPI[KPI queries<br/>SQL]
    KPI --> OUT[Power BI-ready CSVs<br/>region / product / channel / monthly]
```

## Tech stack

- Python 3.10+, Pandas
- SQLite (demo) · MySQL schema + notes included
- Power BI-ready CSV outputs
- `unittest` test suite

## Setup & run

```bash
git clone <your-repo-url>
cd data-pipeline-automation
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python run_pipeline.py           # generate sample data and run everything
python run_pipeline.py --rows 2000
python run_pipeline.py --input data/my_orders.csv   # your own raw CSV
```

A raw CSV needs the same columns as the generated sample:
`order_id, order_date, region, channel, product, category, quantity,
unit_price, discount_pct, customer_segment`.

## Outputs (`outputs/`)

| File | Contents |
|---|---|
| `cleaned_orders.csv` | Clean, analysis-ready orders with gross/discount/net amounts |
| `kpi_by_region.csv` | Orders, units, revenue, avg order value per region |
| `kpi_by_product.csv` | Same KPIs per product |
| `kpi_by_channel.csv` | Same KPIs per sales channel |
| `monthly_kpis.csv` | Monthly trend incl. month-on-month net revenue % |
| `data_quality_report.json` | Rows in/out, duplicates, fills, quarantined rows |
| `orders.db` | SQLite database with the cleaned `orders` table |

**Power BI:** Home → Get Data → Text/CSV → pick any KPI CSV (or
`cleaned_orders.csv` for full drill-down), then build visuals from the
measures. `order_month` + `net_revenue` makes a clean trend chart;
`kpi_by_region` suits a bar/map visual.

## SQL

- `sql/kpi_queries.sql` — region/product/monthly/channel KPIs in standard
  SQL (runs on SQLite and MySQL)
- `sql/mysql_schema.sql` — MySQL `orders` table + loading notes.
  Read DB credentials from environment variables; never commit them.

Quick check against the demo DB:

```bash
sqlite3 outputs/orders.db "SELECT region, ROUND(SUM(net_amount),2) AS net_revenue FROM orders GROUP BY region ORDER BY net_revenue DESC;"
```

## Project structure

```
data-pipeline-automation/
├── run_pipeline.py                 # CLI entry point (generate -> clean -> KPI -> outputs)
├── pipeline/
│   ├── generate_sample_data.py     # seeded messy synthetic dataset
│   ├── etl.py                      # cleaning + data-quality report
│   ├── kpis.py                     # Pandas KPI aggregations
│   └── db.py                       # SQLite load/query helpers
├── sql/
│   ├── kpi_queries.sql
│   └── mysql_schema.sql
├── tests/                          # ETL, KPI, end-to-end tests
├── data/                           # drop your own raw CSV here
└── outputs/                        # generated CSVs/DB/report (git-ignored)
```

## Tests

```bash
python -m unittest discover -s tests -v
```

## Possible next steps

- Schedule the pipeline (cron / Task Scheduler / Airflow)
- Load into MySQL/PostgreSQL instead of SQLite
- Add a Power BI `.pbix` template built on the output CSVs
- Data validation with Great Expectations or Pandera

## Author

K. Sukeshini — B.Tech CSE (2025), Hyderabad.
Interests: data analysis, Python automation, SQL, Power BI, GenAI.
