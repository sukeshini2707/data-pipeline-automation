"""Generate a deterministic, intentionally messy sample sales dataset.

The mess is the point: duplicates, missing values, mixed date formats,
inconsistent casing, and a few invalid rows give the ETL step something
realistic to clean. All data is synthetic — no real customers.
"""

from __future__ import annotations

import random
from datetime import date, timedelta

import pandas as pd

REGIONS = ["Hyderabad", "Bengaluru", "Chennai", "Pune", "Mumbai"]
PRODUCTS = [
    ("Laptop Stand", "Accessories", 1499),
    ("Wireless Mouse", "Accessories", 999),
    ("Mechanical Keyboard", "Accessories", 3499),
    ("USB-C Hub", "Accessories", 2199),
    ("Monitor Light", "Accessories", 2799),
    ("Notebook Pack", "Stationery", 299),
    ("Desk Organiser", "Stationery", 649),
    ("Water Bottle", "Lifestyle", 499),
]
CHANNELS = ["Online", "Retail", "Partner"]


def generate_sample_orders(n_rows: int = 500, seed: int = 42) -> pd.DataFrame:
    rng = random.Random(seed)
    start = date(2025, 1, 1)
    rows = []
    for i in range(1, n_rows + 1):
        product, category, base_price = rng.choice(PRODUCTS)
        order_date = start + timedelta(days=rng.randint(0, 364))
        # Mix date formats like real source systems do.
        if i % 5 == 0:
            order_date_str = order_date.strftime("%d/%m/%Y")
        elif i % 7 == 0:
            order_date_str = order_date.strftime("%d-%b-%Y")
        else:
            order_date_str = order_date.isoformat()
        rows.append(
            {
                "order_id": f"ORD-{i:05d}",
                "order_date": order_date_str,
                "region": rng.choice(REGIONS),
                "channel": rng.choice(CHANNELS),
                "product": product,
                "category": category,
                "quantity": rng.randint(1, 5),
                "unit_price": round(base_price * rng.uniform(0.9, 1.1), 2),
                "discount_pct": rng.choice([0, 0, 5, 10, 15]),
                "customer_segment": rng.choice(["Retail", "SMB", "Enterprise"]),
            }
        )

    df = pd.DataFrame(rows)

    # --- Introduce realistic data-quality issues ---------------------------
    # Exact duplicate rows
    df = pd.concat([df, df.iloc[:10]], ignore_index=True)
    # Missing values
    df.loc[df.index[::37], "region"] = None
    df.loc[df.index[::53], "discount_pct"] = None
    # Inconsistent casing / stray whitespace
    df.loc[df.index[::29], "channel"] = df.loc[df.index[::29], "channel"].str.lower()
    df.loc[df.index[::31], "product"] = " " + df.loc[df.index[::31], "product"] + " "
    # Invalid rows that ETL should quarantine
    invalid = pd.DataFrame(
        [
            {"order_id": "ORD-BAD01", "order_date": "not-a-date", "region": "Pune",
             "channel": "Online", "product": "Wireless Mouse", "category": "Accessories",
             "quantity": 1, "unit_price": 999, "discount_pct": 0,
             "customer_segment": "Retail"},
            {"order_id": "ORD-BAD02", "order_date": "2025-06-15", "region": "Chennai",
             "channel": "Retail", "product": "Notebook Pack", "category": "Stationery",
             "quantity": -2, "unit_price": 299, "discount_pct": 0,
             "customer_segment": "SMB"},
            {"order_id": None, "order_date": "2025-06-16", "region": "Mumbai",
             "channel": "Online", "product": "Water Bottle", "category": "Lifestyle",
             "quantity": 1, "unit_price": 499, "discount_pct": 5,
             "customer_segment": "Retail"},
        ]
    )
    df = pd.concat([df, invalid], ignore_index=True)
    return df.sample(frac=1, random_state=seed).reset_index(drop=True)
