"""Generate a realistic e-commerce dataset (customers, products, orders, items).

Seeded and dependency-light (numpy + pandas). The output loads into SQLite so the
query library can be run end to end with no external database.
"""

from __future__ import annotations

from datetime import date, timedelta
from typing import Dict

import numpy as np
import pandas as pd

CATEGORIES = ["Apparel", "Electronics", "Home", "Beauty", "Sports"]
COUNTRIES = ["US", "UK", "IN", "DE", "CA"]
CHANNELS = ["organic", "paid", "referral", "email"]


def generate_data(n_customers: int = 3000, n_products: int = 40,
                  seed: int = 11, base_day: str = "2024-01-01",
                  days: int = 540) -> Dict[str, pd.DataFrame]:
    rng = np.random.default_rng(seed)
    base = date.fromisoformat(base_day)

    # --- products ---
    products = pd.DataFrame({
        "product_id": np.arange(1, n_products + 1),
        "name": [f"SKU-{i:03d}" for i in range(1, n_products + 1)],
        "category": rng.choice(CATEGORIES, size=n_products),
        "price": np.round(rng.uniform(8, 220, size=n_products), 2),
    })

    # --- customers ---
    signup_offset = rng.integers(0, days - 30, size=n_customers)
    customers = pd.DataFrame({
        "customer_id": np.arange(1, n_customers + 1),
        "signup_date": [base + timedelta(days=int(o)) for o in signup_offset],
        "country": rng.choice(COUNTRIES, size=n_customers, p=[0.45, 0.15, 0.2, 0.1, 0.1]),
        "channel": rng.choice(CHANNELS, size=n_customers, p=[0.4, 0.3, 0.15, 0.15]),
    })

    # --- orders (repeat purchases, higher for referral/email) ---
    chan_mult = {"organic": 1.0, "paid": 0.8, "referral": 1.6, "email": 1.4}
    order_rows = []
    oid = 1
    for _, c in customers.iterrows():
        lam = 1.6 * chan_mult[c["channel"]]
        k = rng.poisson(lam)
        for _ in range(k):
            gap = int(rng.exponential(45)) + 1
            odate = c["signup_date"] + timedelta(days=gap + int(rng.integers(0, 30)))
            if (odate - base).days >= days:
                continue
            status = rng.choice(["completed", "returned", "cancelled"], p=[0.88, 0.08, 0.04])
            order_rows.append((oid, c["customer_id"], odate, status))
            oid += 1
    orders = pd.DataFrame(order_rows, columns=["order_id", "customer_id", "order_date", "status"])

    # --- order items ---
    item_rows = []
    prod_ids = products["product_id"].values
    prod_price = dict(zip(products["product_id"], products["price"]))
    for order_id in orders["order_id"].values:
        for _ in range(int(rng.integers(1, 5))):
            pid = int(rng.choice(prod_ids))
            qty = int(rng.integers(1, 4))
            item_rows.append((order_id, pid, qty, prod_price[pid]))
    order_items = pd.DataFrame(item_rows, columns=["order_id", "product_id", "quantity", "unit_price"])

    # Normalize date columns to ISO strings for SQLite.
    customers["signup_date"] = pd.to_datetime(customers["signup_date"]).dt.strftime("%Y-%m-%d")
    orders["order_date"] = pd.to_datetime(orders["order_date"]).dt.strftime("%Y-%m-%d")

    return {"customers": customers, "products": products,
            "orders": orders, "order_items": order_items}
