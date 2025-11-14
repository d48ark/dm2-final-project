
from pathlib import Path
import pandas as pd

from src.config import BRONZE_DIR, SILVER_DIR


def load_bronze_table(name: str) -> pd.DataFrame:
    """Helper to load a bronze parquet table by name."""
    path = BRONZE_DIR / f"{name}.parquet"
    df = pd.read_parquet(path)
    print(f"Loaded bronze table {name} from {path} with shape {df.shape}")
    return df


def write_silver_table(df: pd.DataFrame, name: str):
    """Helper to write a silver parquet table by name."""
    SILVER_DIR.mkdir(parents=True, exist_ok=True)
    path = SILVER_DIR / f"{name}.parquet"
    df.to_parquet(path, index=False)
    print(f"  Wrote silver table {name} -> {path} (shape={df.shape})")


def build_silver_layer():
    print("=== Building SILVER layer ===")

    # -------- Orders --------
    orders = load_bronze_table("orders").copy()

    # Convert ordered_at to datetime
    orders["ordered_at"] = pd.to_datetime(orders["ordered_at"], errors="coerce")

    # Ensure numeric types
    for col in ["subtotal", "tax_paid", "order_total"]:
        orders[col] = pd.to_numeric(orders[col], errors="coerce")

    write_silver_table(orders, "orders")

    # -------- Order Items --------
    order_items = load_bronze_table("order_items").copy()

    # No numeric columns here, but we can enforce that IDs are strings
    order_items["id"] = order_items["id"].astype(str)
    order_items["order_id"] = order_items["order_id"].astype(str)
    order_items["sku"] = order_items["sku"].astype(str)

    write_silver_table(order_items, "order_items")

    # -------- Products --------
    products = load_bronze_table("products").copy()

    products["price"] = pd.to_numeric(products["price"], errors="coerce")
    products["sku"] = products["sku"].astype(str)

    write_silver_table(products, "products")

    # -------- Customers --------
    customers = load_bronze_table("customers").copy()
    customers["id"] = customers["id"].astype(str)
    write_silver_table(customers, "customers")

    # -------- Stores --------
    stores = load_bronze_table("stores").copy()

    stores["opened_at"] = pd.to_datetime(stores["opened_at"], errors="coerce")
    stores["tax_rate"] = pd.to_numeric(stores["tax_rate"], errors="coerce")
    stores["id"] = stores["id"].astype(str)

    write_silver_table(stores, "stores")

    # -------- Suppliers --------
    suppliers = load_bronze_table("suppliers").copy()

    suppliers["cost"] = pd.to_numeric(suppliers["cost"], errors="coerce")
    suppliers["perishable"] = suppliers["perishable"].astype(bool)
    suppliers["sku"] = suppliers["sku"].astype(str)

    write_silver_table(suppliers, "suppliers")

    print("\n Silver layer built successfully.")


if __name__ == "__main__":
    build_silver_layer()
