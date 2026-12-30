"""ETL cleaning step: raw orders -> clean, analysis-ready orders.

Returns the cleaned frame plus a small data-quality report so every
dropped/fixed row is accounted for (no silent data loss).
"""

from __future__ import annotations

import pandas as pd


def clean_orders(raw: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    report: dict = {"rows_in": int(len(raw))}
    df = raw.copy()

    # 1. Normalise text fields
    for col in ["order_id", "region", "channel", "product", "category",
                "customer_segment"]:
        df[col] = df[col].astype("string").str.strip()
    df["channel"] = df["channel"].str.title()
    df["region"] = df["region"].str.title()

    # 2. Drop exact duplicates and duplicate order_ids (keep first)
    before = len(df)
    df = df.drop_duplicates()
    df = df.drop_duplicates(subset=["order_id"], keep="first")
    report["duplicates_removed"] = int(before - len(df))

    # 3. Parse mixed-format dates; unparseable -> NaT -> quarantined below
    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce",
                                      format="mixed", dayfirst=True)

    # 4. Numeric coercion and sensible fills
    for col in ["quantity", "unit_price", "discount_pct"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    report["discounts_filled_zero"] = int(df["discount_pct"].isna().sum())
    df["discount_pct"] = df["discount_pct"].fillna(0)
    report["regions_filled_unknown"] = int(df["region"].isna().sum())
    df["region"] = df["region"].fillna("Unknown")

    # 5. Quarantine invalid rows instead of silently keeping them
    invalid_mask = (
        df["order_id"].isna()
        | (df["order_id"] == "")
        | df["order_date"].isna()
        | df["quantity"].isna()
        | (df["quantity"] <= 0)
        | df["unit_price"].isna()
        | (df["unit_price"] < 0)
        | (df["discount_pct"] < 0)
        | (df["discount_pct"] > 100)
    )
    report["invalid_rows_quarantined"] = int(invalid_mask.sum())
    df = df.loc[~invalid_mask].copy()

    # 6. Derived measures
    df["quantity"] = df["quantity"].astype(int)
    df["gross_amount"] = (df["quantity"] * df["unit_price"]).round(2)
    df["discount_amount"] = (df["gross_amount"] * df["discount_pct"] / 100).round(2)
    df["net_amount"] = (df["gross_amount"] - df["discount_amount"]).round(2)
    df["order_month"] = df["order_date"].dt.to_period("M").astype(str)

    df = df.sort_values(["order_date", "order_id"]).reset_index(drop=True)
    report["rows_out"] = int(len(df))
    return df, report
