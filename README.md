# SQL Analytics Warehouse (`sqlwarehouse`)

![SQL](https://img.shields.io/badge/SQL-window%20functions%20%C2%B7%20CTEs-336791)
![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![Tests](https://img.shields.io/badge/tests-8%20passing-brightgreen)
![License](https://img.shields.io/badge/license-MIT-green)

A **synthetic e-commerce data warehouse** plus a library of **advanced analytical
SQL** — the queries a data analyst writes against a cloud warehouse every day,
built on **CTEs and window functions** (`LAG`, `NTILE`, `RANK`, `ROW_NUMBER`,
`SUM/AVG OVER`). Everything runs on SQLite with **no external database**.

```
generate (customers · products · orders · order_items) → load into SQLite → 7 analytical queries
```

> Advanced-SQL analysis of the kind emphasized in the **Google Advanced Data
> Analytics** and **MS Business Analytics** programs, packaged with tested,
> reproducible tooling.

## Schema

```
customers(customer_id, signup_date, country, channel)
products(product_id, name, category, price)
orders(order_id, customer_id, order_date, status)          -- completed | returned | cancelled
order_items(order_id, product_id, quantity, unit_price)
```

## The query library (`queries/`)

| Query | Business question | SQL technique |
| --- | --- | --- |
| `monthly_revenue` | How is revenue growing month over month? | CTEs + `LAG()` for MoM change |
| `running_revenue` | Cumulative revenue & 3-month moving average | `SUM/AVG OVER` with window frames |
| `customer_ltv` | Who are our highest-value customers? | aggregation + `NTILE(10)` deciles + `RANK()` |
| `top_products_per_category` | Top 3 products in each category & their share | `ROW_NUMBER()` + `SUM() OVER (PARTITION BY)` |
| `cohort_retention` | Do signup cohorts keep buying? | CTEs + derived month index + size join |
| `rfm_segments` | Segment customers (Champions, At risk…) | `NTILE(5)` R/F/M scoring + `CASE` labels |
| `new_vs_returning` | New vs returning revenue each month | `ROW_NUMBER()` first-purchase flag |

## Sample output

`monthly_revenue` (MoM growth):

```
     ym   revenue  orders  mom_change  mom_pct
2024-03  98212.98     184    43768.64     80.4
2024-04 126124.03     243    27911.05     28.4
2024-06 112882.83     247   -17438.91    -13.4
```

`rfm_segments` (customer segmentation):

```
 customer_id  recency_days  frequency  monetary  r  f  m  rfm  segment
         944            50          6   4712.87  5  5  5  555  Champions
        1721           340          7   5356.55  2  5  5  255  Loyal
```

## Quickstart

```bash
git clone https://github.com/riteshmamidi0905-lab/sql-analytics-warehouse.git
cd sql-analytics-warehouse
pip install -e ".[dev]"

python examples/run.py     # builds the warehouse, runs all 7 queries, writes outputs/*.csv
pytest -q                  # 8 passing tests (every query executes + result invariants)
```

Run a single query from Python:

```python
from sqlwarehouse import build_db, run_query_file
conn = build_db(seed=11)
print(run_query_file(conn, "customer_ltv").head())
```

The `.sql` files stand on their own — open `queries/` to read the analysis
directly, or point them at any warehouse (Snowflake/BigQuery/Postgres) with only
minor dialect tweaks (`substr` date handling, `QUALIFY`).

## Project layout

```
queries/               # 7 documented analytical SQL files
sqlwarehouse/
  generate.py          # seeded e-commerce data generator
  db.py                # build SQLite warehouse (+ indexes) and run queries
examples/run.py        # build + run everything, export CSVs
tests/                 # 8 passing tests
```

## License

MIT © Ritesh Mamidi
