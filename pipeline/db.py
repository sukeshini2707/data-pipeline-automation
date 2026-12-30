"""Load cleaned orders into SQLite (demo) — MySQL notes in README/sql.

SQLite keeps the demo zero-setup. The schema and KPI queries use
standard SQL that ports to MySQL with minor type changes
(see sql/mysql_schema.sql).
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

SCHEMA = """
CREATE TABLE IF NOT EXISTS orders (
    order_id         TEXT PRIMARY KEY,
    order_date       TEXT NOT NULL,
    order_month      TEXT NOT NULL,
    region           TEXT NOT NULL,
    channel          TEXT NOT NULL,
    product          TEXT NOT NULL,
    category         TEXT NOT NULL,
    customer_segment TEXT,
    quantity         INTEGER NOT NULL,
    unit_price       REAL NOT NULL,
    discount_pct     REAL NOT NULL,
    gross_amount     REAL NOT NULL,
    discount_amount  REAL NOT NULL,
    net_amount       REAL NOT NULL
);
"""


def load_to_sqlite(df: pd.DataFrame, db_path: Path | str) -> int:
    """Replace the orders table with the cleaned frame. Returns row count."""
    columns = [
        "order_id", "order_date", "order_month", "region", "channel",
        "product", "category", "customer_segment", "quantity", "unit_price",
        "discount_pct", "gross_amount", "discount_amount", "net_amount",
    ]
    export = df[columns].copy()
    export["order_date"] = export["order_date"].dt.strftime("%Y-%m-%d")
    with sqlite3.connect(db_path) as conn:
        conn.execute("DROP TABLE IF EXISTS orders")
        conn.execute(SCHEMA)
        export.to_sql("orders", conn, if_exists="append", index=False)
        count = conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
    return int(count)


def query_sqlite(db_path: Path | str, sql: str) -> pd.DataFrame:
    with sqlite3.connect(db_path) as conn:
        return pd.read_sql_query(sql, conn)
