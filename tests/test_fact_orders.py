# tests/test_fact_orders.py

import pandas as pd
from src.config import GOLD_DIR, SILVER_DIR


def test_fact_orders_exists_and_has_columns():
    """
    Check that the gold fact_orders table exists,
    is not empty, and has the key columns needed
    for analytics and the dashboard.
    """
    path = GOLD_DIR / "fact_orders.parquet"
    assert path.exists(), f"{path} does not exist. Run transform_gold / pipeline first."

    df = pd.read_parquet(path)
    assert not df.empty, "fact_orders is empty."

    required_cols = [
        "order_id",
        "order_total",
        "item_count",
        "customer",
        "store_id",
        "store_name",
        "order_date",
        "order_year",
        "order_month",
        "ticket_count",
    ]
    for col in required_cols:
        assert col in df.columns, f"Missing required column in fact_orders: {col}"


def test_order_totals_non_negative():
    """
    Business rule check: order_total should never be negative.
    """
    path = GOLD_DIR / "fact_orders.parquet"
    df = pd.read_parquet(path)

    assert (df["order_total"] >= 0).all(), "Some orders have negative order_total values."


def test_silver_orders_datetime_type():
    """
    Check that the silver orders table has ordered_at as datetime,
    which proves the Silver transformation did typing correctly.
    """
    path = SILVER_DIR / "orders.parquet"
    assert path.exists(), f"{path} does not exist. Run transform_silver / pipeline first."

    df = pd.read_parquet(path)
    dtype_str = str(df["ordered_at"].dtype)

    assert "datetime64" in dtype_str, f"'ordered_at' is not datetime64, got {dtype_str}"
