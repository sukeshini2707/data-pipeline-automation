"""KPI aggregations over cleaned orders (Pandas side).

The same KPIs are also expressed in SQL in sql/kpi_queries.sql so the
project shows both approaches agreeing on the same numbers.
"""

from __future__ import annotations

import pandas as pd


def _summarise(df: pd.DataFrame, group_col: str) -> pd.DataFrame:
    grouped = (
        df.groupby(group_col, as_index=False)
        .agg(
            orders=("order_id", "nunique"),
            units_sold=("quantity", "sum"),
            gross_revenue=("gross_amount", "sum"),
            discount_total=("discount_amount", "sum"),
            net_revenue=("net_amount", "sum"),
        )
        .sort_values("net_revenue", ascending=False)
        .reset_index(drop=True)
    )
    grouped["avg_order_value"] = (
        grouped["net_revenue"] / grouped["orders"]
    ).round(2)
    for col in ["gross_revenue", "discount_total", "net_revenue"]:
        grouped[col] = grouped[col].round(2)
    return grouped


def kpi_by_region(df: pd.DataFrame) -> pd.DataFrame:
    return _summarise(df, "region")


def kpi_by_product(df: pd.DataFrame) -> pd.DataFrame:
    return _summarise(df, "product")


def kpi_by_channel(df: pd.DataFrame) -> pd.DataFrame:
    return _summarise(df, "channel")


def monthly_kpis(df: pd.DataFrame) -> pd.DataFrame:
    monthly = _summarise(df, "order_month").sort_values("order_month")
    monthly = monthly.reset_index(drop=True)
    monthly["net_revenue_mom_pct"] = (
        monthly["net_revenue"].pct_change() * 100
    ).round(2)
    return monthly
