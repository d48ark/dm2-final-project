from pathlib import Path
import pandas as pd

from src.config import SILVER_DIR, GOLD_DIR, BRONZE_DIR


def load_silver_table(name: str) -> pd.DataFrame:
    """Helper to load a silver parquet table by name."""
    path = SILVER_DIR / f"{name}.parquet"
    df = pd.read_parquet(path)
    print(f"Loaded silver table {name} from {path} with shape {df.shape}")
    return df


def write_gold_table(df: pd.DataFrame, name: str):
    """Helper to write a gold parquet table by name."""
    GOLD_DIR.mkdir(parents=True, exist_ok=True)
    path = GOLD_DIR / f"{name}.parquet"
    df.to_parquet(path, index=False)
    print(f"  Wrote gold table {name} -> {path} (shape={df.shape})")


def load_tickets_if_available() -> pd.DataFrame | None:
    """
    Load tickets from bronze layer if tickets.parquet exists.
    We keep this optional, so pipeline works even without tickets.jsonl.
    """
    path = BRONZE_DIR / "tickets.parquet"
    if not path.exists():
        print("⚠️ tickets.parquet not found in bronze. Gold layer will not include ticket counts yet.")
        return None

    tickets = pd.read_parquet(path)
    print(f"Loaded tickets from {path} with shape {tickets.shape}")
    return tickets


def build_gold_layer():
    print("=== Building GOLD layer ===")

    # ---------- Load silver base tables ----------
    orders = load_silver_table("orders")
    order_items = load_silver_table("order_items")
    products = load_silver_table("products")
    customers = load_silver_table("customers")
    stores = load_silver_table("stores")
    suppliers = load_silver_table("suppliers")

    # ---------- Build fact_orders ----------

    # 1) Items per order (simple metric)
    items_per_order = (
        order_items
        .groupby("order_id")
        .agg(
            item_count=("id", "count"),
            distinct_skus=("sku", "nunique"),
        )
        .reset_index()
    )
    print(f"Computed items_per_order with shape {items_per_order.shape}")

    # 2) Join items_per_order with orders
    fact_orders = orders.merge(
        items_per_order,
        left_on="id",
        right_on="order_id",
        how="left",
    )

    # If some orders have no items, set counts to 0
    fact_orders["item_count"] = fact_orders["item_count"].fillna(0).astype(int)
    fact_orders["distinct_skus"] = fact_orders["distinct_skus"].fillna(0).astype(int)

    # Drop helper join column
    fact_orders = fact_orders.drop(columns=["order_id"])

    # 3) Join with customers to get customer_name
    customers_renamed = customers.rename(columns={"id": "customer_id", "name": "customer_name"})
    fact_orders = fact_orders.merge(
        customers_renamed,
        left_on="customer",
        right_on="customer_id",
        how="left",
    )

    # 4) Join with stores to get store_name, tax_rate, opened_at
    stores_renamed = stores.rename(columns={"id": "store_id_dim", "name": "store_name"})
    fact_orders = fact_orders.merge(
        stores_renamed,
        left_on="store_id",
        right_on="store_id_dim",
        how="left",
    )

    # 5) Date features for easier analysis
    fact_orders["order_date"] = fact_orders["ordered_at"].dt.date
    fact_orders["order_year"] = fact_orders["ordered_at"].dt.year
    fact_orders["order_month"] = fact_orders["ordered_at"].dt.month
    fact_orders["order_day"] = fact_orders["ordered_at"].dt.day

    # Rename some columns for clarity in gold
    fact_orders = fact_orders.rename(
        columns={
            "id": "order_id",
        }
    )

    # 6) Optional: ticket counts per order
    tickets = load_tickets_if_available()
    if tickets is not None:
        # We assume tickets table has a column named 'order_id'
        if "order_id" in tickets.columns:
            ticket_counts = (
                tickets
                .dropna(subset=["order_id"])
                .groupby("order_id")
                .size()
                .reset_index(name="ticket_count")
            )
            print(f"Computed ticket_counts with shape {ticket_counts.shape}")

            fact_orders = fact_orders.merge(
                ticket_counts,
                on="order_id",
                how="left",
            )
            fact_orders["ticket_count"] = fact_orders["ticket_count"].fillna(0).astype(int)
        else:
            print("⚠️ tickets table does not contain 'order_id' column. Skipping ticket counts.")
            fact_orders["ticket_count"] = 0
    else:
        # No tickets available yet
        fact_orders["ticket_count"] = 0

    # 7) Save fact_orders
    write_gold_table(fact_orders, "fact_orders")

    # ---------- Dim tables (simple copies from silver) ----------

    # dim_products: join products with suppliers on sku (if present)
    if "sku" in products.columns and "sku" in suppliers.columns:
        dim_products = products.merge(
            suppliers,
            on="sku",
            how="left",
            suffixes=("_product", "_supplier"),
        )
    else:
        dim_products = products.copy()

    write_gold_table(dim_products, "dim_products")

    # dim_customers
    dim_customers = customers.rename(columns={"id": "customer_id"})
    write_gold_table(dim_customers, "dim_customers")

    # dim_stores
    dim_stores = stores.rename(columns={"id": "store_id"})
    write_gold_table(dim_stores, "dim_stores")

    print("\n Gold layer built successfully.")


if __name__ == "__main__":
    build_gold_layer()
