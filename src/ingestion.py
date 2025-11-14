
from pathlib import Path
import requests
import pandas as pd

from src.config import (
    ORDERS_CSV,
    ORDER_ITEMS_CSV,
    PRODUCTS_CSV,
    CUSTOMERS_CSV,
    STORES_CSV,
    SUPPLIERS_CSV,
    TICKETS_JSONL_LOCAL,
    RAW_DIR,
    AZURE_SAS_FULL_URL,
    USE_SAS_DOWNLOAD,
)


def download_tickets_jsonl():
    """
    Try to download tickets JSONL from Azure Blob using the SAS URL
    defined in the .env file.

    Behaviour:
    - If USE_SAS_DOWNLOAD is False      -> skip download (no error)
    - If AZURE_SAS_FULL_URL is empty    -> skip download (no error)
    - If file already exists locally    -> skip download
    - On any HTTP error (403, expired, etc.) -> print warning and continue
    """
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    # Feature flag: allow turning SAS download on/off from .env
    if not USE_SAS_DOWNLOAD:
        print("SAS download disabled (USE_SAS_DOWNLOAD=false). Skipping tickets download.")
        return

    if not AZURE_SAS_FULL_URL:
        print("No AZURE_SAS_FULL_URL configured in .env. Skipping tickets download.")
        return

    # If the file is already there, don't download again
    if Path(TICKETS_JSONL_LOCAL).exists():
        print(f"Tickets file already exists at {TICKETS_JSONL_LOCAL}, skipping download.")
        return

    print("Downloading tickets JSONL from Azure Blob via SAS URL...")
    try:
        response = requests.get(AZURE_SAS_FULL_URL, timeout=30)
        response.raise_for_status()  # may raise HTTPError
    except requests.exceptions.RequestException as e:
        print("\n Could not download tickets.jsonl from Azure.")
        print(f"Reason: {e}")
        print(
            f"\n You can still continue the project.\n"
            f"   Later, if you get a working SAS URL or the tickets.jsonl file itself,\n"
            f"   save it here: {TICKETS_JSONL_LOCAL}\n"
            "   Then the rest of the pipeline will automatically include it.\n"
        )
        return

    with open(TICKETS_JSONL_LOCAL, "wb") as f:
        f.write(response.content)

    print(f" Saved tickets to {TICKETS_JSONL_LOCAL}")


def load_csvs():
    """Load all local CSVs into DataFrames."""
    print("Loading CSV files...")
    orders = pd.read_csv(ORDERS_CSV)
    order_items = pd.read_csv(ORDER_ITEMS_CSV)
    products = pd.read_csv(PRODUCTS_CSV)
    customers = pd.read_csv(CUSTOMERS_CSV)
    stores = pd.read_csv(STORES_CSV)
    suppliers = pd.read_csv(SUPPLIERS_CSV)

    print("Loaded:")
    print("  orders:", orders.shape, "from", ORDERS_CSV.name)
    print("  order_items:", order_items.shape, "from", ORDER_ITEMS_CSV.name)
    print("  products:", products.shape, "from", PRODUCTS_CSV.name)
    print("  customers:", customers.shape, "from", CUSTOMERS_CSV.name)
    print("  stores:", stores.shape, "from", STORES_CSV.name)
    print("  suppliers:", suppliers.shape, "from", SUPPLIERS_CSV.name)

    return {
        "orders": orders,
        "order_items": order_items,
        "products": products,
        "customers": customers,
        "stores": stores,
        "suppliers": suppliers,
    }


def load_tickets():
    """
    Load tickets JSONL if present.
    If not present, just print a warning and return None.
    """
    if not Path(TICKETS_JSONL_LOCAL).exists():
        print(f" tickets.jsonl not found at {TICKETS_JSONL_LOCAL}. Skipping tickets for now.")
        return None

    print("Loading tickets JSONL...")
    tickets = pd.read_json(TICKETS_JSONL_LOCAL, lines=True)
    print("tickets:", tickets.shape)
    return tickets


if __name__ == "__main__":
    # 1) Try downloading tickets 
    download_tickets_jsonl()

    # 2) Load CSVs 
    dfs = load_csvs()

    # 3) Try to load tickets when available
    tickets_df = load_tickets()

    print("\nSample orders:")
    print(dfs["orders"].head())

    if tickets_df is not None:
        print("\nSample tickets:")
        print(tickets_df.head())
    else:
        print("\nNo tickets data loaded yet (waiting for valid tickets.jsonl).")
