"""Build the warehouse and run every analytical query.

    python examples/run.py
"""

from pathlib import Path

from sqlwarehouse import build_db, run_query_file, list_queries

ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    conn = build_db(seed=11)
    (ROOT / "outputs").mkdir(exist_ok=True)
    for name in list_queries():
        df = run_query_file(conn, name)
        df.to_csv(ROOT / "outputs" / f"{name}.csv", index=False)
        print(f"\n===== {name}  ({len(df)} rows) =====")
        print(df.head(8).to_string(index=False))
    conn.close()
    print(f"\nWrote {len(list_queries())} result sets to outputs/")


if __name__ == "__main__":
    main()
