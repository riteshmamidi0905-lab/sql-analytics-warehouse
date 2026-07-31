"""sqlwarehouse — a synthetic e-commerce warehouse + advanced-SQL analytics library.

Generates a realistic customers / products / orders / order_items dataset, loads
it into SQLite, and runs a library of analytical queries built on CTEs and window
functions (LAG, NTILE, RANK, ROW_NUMBER, SUM/AVG OVER).
"""

from .generate import generate_data
from .db import build_db, run_query, run_query_file, list_queries

__all__ = ["generate_data", "build_db", "run_query", "run_query_file", "list_queries"]
__version__ = "0.1.0"
