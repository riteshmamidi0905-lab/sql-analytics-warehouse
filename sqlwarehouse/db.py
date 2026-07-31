"""Build a SQLite warehouse from the generated data and run query files."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Dict, Optional

import pandas as pd

from .generate import generate_data

QUERY_DIR = Path(__file__).resolve().parent.parent / "queries"


def build_db(path: str = ":memory:", data: Optional[Dict[str, pd.DataFrame]] = None,
             seed: int = 11) -> sqlite3.Connection:
    """Create a SQLite connection loaded with the dataset (+ helpful indexes)."""
    data = data or generate_data(seed=seed)
    conn = sqlite3.connect(path)
    for name, df in data.items():
        df.to_sql(name, conn, if_exists="replace", index=False)
    cur = conn.cursor()
    cur.executescript("""
        CREATE INDEX IF NOT EXISTS idx_orders_customer ON orders(customer_id);
        CREATE INDEX IF NOT EXISTS idx_orders_date ON orders(order_date);
        CREATE INDEX IF NOT EXISTS idx_items_order ON order_items(order_id);
        CREATE INDEX IF NOT EXISTS idx_items_product ON order_items(product_id);
    """)
    conn.commit()
    return conn


def run_query(conn: sqlite3.Connection, sql: str) -> pd.DataFrame:
    return pd.read_sql_query(sql, conn)


def run_query_file(conn: sqlite3.Connection, name: str) -> pd.DataFrame:
    """Run a .sql file from the queries/ directory by name (with or without suffix)."""
    p = QUERY_DIR / (name if name.endswith(".sql") else f"{name}.sql")
    return run_query(conn, p.read_text(encoding="utf-8"))


def list_queries() -> list[str]:
    return sorted(p.stem for p in QUERY_DIR.glob("*.sql"))
