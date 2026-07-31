import pytest

from sqlwarehouse import build_db, run_query_file, list_queries, generate_data


@pytest.fixture(scope="module")
def conn():
    c = build_db(seed=11)
    yield c
    c.close()


def test_all_queries_execute(conn):
    names = list_queries()
    assert len(names) == 7
    for name in names:
        df = run_query_file(conn, name)
        assert len(df) > 0, f"{name} returned no rows"


def test_generate_referential_integrity():
    d = generate_data(n_customers=500, seed=1)
    assert set(d["order_items"]["order_id"]).issubset(set(d["orders"]["order_id"]))
    assert set(d["orders"]["customer_id"]).issubset(set(d["customers"]["customer_id"]))
    assert set(d["order_items"]["product_id"]).issubset(set(d["products"]["product_id"]))


def test_monthly_revenue_has_growth_columns(conn):
    df = run_query_file(conn, "monthly_revenue")
    assert {"ym", "revenue", "mom_change", "mom_pct"} <= set(df.columns)
    assert (df["revenue"] > 0).all()
    assert df["mom_change"].isna().iloc[0]      # first month has no prior


def test_ltv_deciles_and_ranks(conn):
    df = run_query_file(conn, "customer_ltv")
    assert set(df["ltv_decile"].unique()) <= set(range(1, 11))
    assert df["ltv_rank"].min() == 1
    assert df["ltv"].is_monotonic_decreasing


def test_top_products_max_three_per_category(conn):
    df = run_query_file(conn, "top_products_per_category")
    assert (df.groupby("category").size() <= 3).all()
    assert (df["rank_in_cat"] <= 3).all()


def test_cohort_retention_is_a_valid_percentage(conn):
    # Cohorts are keyed on signup month; retention measures *ordering* activity,
    # so month 0 is the share who ordered in their signup month (not 100%).
    df = run_query_file(conn, "cohort_retention")
    assert df["retention_pct"].between(0, 100).all()
    assert (df["month_offset"] >= 0).all()
    assert (df["active_customers"] <= df["cohort_size"]).all()


def test_rfm_scores_in_range(conn):
    df = run_query_file(conn, "rfm_segments")
    for col in ("r_score", "f_score", "m_score"):
        assert df[col].between(1, 5).all()
    assert df["segment"].notna().all()


def test_new_vs_returning_percentages_sum_to_100(conn):
    df = run_query_file(conn, "new_vs_returning")
    by_month = df.groupby("ym")["pct_of_month"].sum()
    assert ((by_month - 100.0).abs() < 0.5).all()
